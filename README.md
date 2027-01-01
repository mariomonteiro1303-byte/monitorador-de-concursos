# Monitor de Concursos

Versão 2.0.2

## Correções da versão 2.0.2

- Consultas HTTP com timeouts de conexão/leitura e uma tentativa adicional em falhas transitórias.
- Reutilização de HTML já baixado e registro de falhas de documentos/PDFs.
- Filtros para cadernos de prova, notas oficiais, desistências e atos judiciais; PDF sem texto é sinalizado para revisão.
- Biblioteca fontTools para melhorar a leitura de fontes de determinados PDFs.
- Uma coleta parcial permanece explícita no e-mail, no log e no resumo do Actions, sem mascarar falhas totais ou de envio.
- Execuções enfileiradas leem o estado atualizado da main; o push do estado tenta integrar alterações externas sem sobrescrever conflitos.

## Correções da versão 2.0.1

- Testes de inscrições com relógio controlado, incluindo início, fim, encerramento e virada do ano.
- Classificação pela data civil de `America/Fortaleza`, inclusive em runners UTC.
- Filtros de títulos sem dependência de um ano fixo.
- CI de Pull Requests independente da coleta real, sem credenciais SMTP e sem alteração do estado.

## O que esta versão faz

- Consulta páginas de fontes oficiais configuradas em `fontes.yml`.
- Prioriza links que parecem editais de abertura e exclui termos de retificação, resultado, convocação, nomeação e atos correlatos.
- Lê texto de páginas HTML e PDFs pesquisáveis (não faz OCR em PDFs escaneados).
- Produz os 11 campos padronizados, mantendo `Não informado` quando não há evidência suficiente.
- Acrescenta o status das inscrições quando as datas/texto permitem uma classificação cautelosa.
- Envia um e-mail com novos editais ou alterações de conteúdo.
- Usa `monitor_state.json` para evitar o reenvio diário de um edital sem alterações.
- Propaga falha de SMTP, ausência total de fontes acessíveis ou estado inválido para o GitHub Actions. Uma coleta parcial termina com aviso e resumo por fonte, não como falha integral.

## Fontes e cobertura

As fontes em `fontes.yml` são uma primeira cobertura confirmada de páginas oficiais do Piauí, ALECE/Ceará, Pernambuco, Bahia e uma fonte municipal do Maranhão. A cobertura não é exaustiva para todos os órgãos/municípios. O Tocantins ainda precisa de um portal central funcional confirmado para ser habilitado sem inventar endpoint. A extração de páginas específicas precisa ser verificada pela execução real do GitHub Actions. A rota de seleções simplificadas de PE foi atualizada para a seção oficial de concursos; isso não comprova que o runner consiga alcançar o domínio.

## Segredos do GitHub

Em Settings > Secrets and variables > Actions, configure:

- `EMAIL_REMETENTE`: endereço Gmail que envia o relatório.
- `EMAIL_SENHA`: senha de app do Gmail.
- `EMAIL_DESTINATARIO`: endereço que recebe o relatório.

O código usa `smtp.gmail.com`, porta 587 e STARTTLS.

## Testes

Instale as dependências e execute:

```bash
python -m pip install -r requirements.txt
python -m py_compile monitor.py test_smtp.py
python -m unittest discover -s tests -v
```

Teste de e-mail manual no GitHub: Actions > Teste de envio de e-mail > Run workflow.

Teste completo: Actions > Monitor de Concursos > Run workflow.

Se o workflow estiver desativado por inatividade, abra a aba Actions, selecione Monitor de Concursos e reative-o após revisar e integrar as correções. Execute o teste completo manualmente para confirmar as fontes e o SMTP. A CI de PR valida somente sintaxe e testes isolados; não comprova o acesso aos portais oficiais.

## Persistência de estado

O workflow tem `contents: write` para atualizar `monitor_state.json`. Executa somente na main e obtém o estado mais recente ao sair da fila. O estado só é gravado depois que o SMTP aceita uma notificação com novidades.

Se houver uma mudança externa na main durante a coleta, o workflow tenta rebase e push novamente, sem usar force. Conflitos reais no arquivo de estado ou falhas de permissão/escrita continuam sendo sinalizados como falha; não são sobrescritos. Um envio aceito seguido de falha de persistência ainda pode exigir conferência manual e resultar em novo aviso na próxima coleta. A identidade dos registros existentes não foi migrada nesta versão.

O relatório diário sem novidades continua sendo enviado, distinguindo cobertura completa de parcial. Em caso de falha total, o monitor tenta enviar o diagnóstico, não atualiza o estado e retorna erro. Para validação local sem e-mail ou persistência, defina `ENVIAR_EMAIL=false` antes de executar `python monitor.py`.
