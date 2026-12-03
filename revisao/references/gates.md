# Gates do código

Vale para qualquer projeto/stack. Cada gate que falhar vira achado no relatório.

**Fora do escopo desta skill:** fazer commit, criar ou mudar branch, dividir em MRs/commits, montar descrição ou abrir MR. Quem cuida disso são as skills `commit` e `mr`. A revisão só **aponta** problemas no código. Não avalia nem comenta tamanho do diff, mistura de assuntos, divisão em commits/MRs, ordem de entrega, nem descrição/título/texto da MR.

## Gates

1. **Sem dev-tool no código de produção:** rota extra para túnel, reescrita global de URL, middleware só de dev, plugin de hot-reload, script de boot multi-processo, imagem de produção com pacote de teste, comando que quebra em worktree.
2. **Sem arquivo local/gerado:** ignore de agente, ajuste de `.gitignore` só para ferramenta, doc gerada, `console.log`/`TODO`/credencial esquecidos.
3. **Testes verdes:** suíte completa rodada (`fluxo.md` passo 4). Falha causada pelo diff = `bloqueia`.
4. **Segurança:** todo `id/slug` filtrado por dono + escopo (tenant/loja). Trocar ID na URL não pode vazar dado de outro.
5. **Migração declarada:** mudança de schema vem com procedimento: script, ordem de deploy, compatibilidade com dado legado, rollback sem perda.
6. **Pipeline só do app:** banco/serviço externo considerado já rodando. Sem amarrar container de banco, sem env duplicada, sem host fixo.
7. **Produção:** lock/arquivo temporário declara onde vale (ex.: só no mesmo container); mudança em storage, upload, e-mail ou pagamento considera os arquivos e dados já em produção; quebra de contrato de API diz o que quebra, quem consome e por quanto tempo o formato antigo fica.
