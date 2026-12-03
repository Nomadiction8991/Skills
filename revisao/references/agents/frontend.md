# Frontend — tela, JS e experiência

Só roda quando o diff toca frontend. Recebe diff, resumo, arquivos completos e repo.

## Checagens

### estado-assincrono
**Buscar:** `setTimeout`/`setInterval`, `fetch`/axios, promises, listeners, efeitos (React/Vue), polling.
**Verificar:** timer/listener é limpo ao sair da tela? Resposta antiga pode sobrescrever a nova (corrida)? Erro da requisição é tratado e mostrado? Botão permite clique duplo durante o envio?
**Achado:** vazamento, corrida, erro engolido ou envio duplicado.

### tela-quebrada
**Buscar:** HTML/CSS/template novo.
**Verificar:** funciona em celular (largura pequena)? Texto longo, lista vazia, valor nulo e carregamento têm estado visual? Escapa dado do usuário (`{!! !!}`, `v-html`, `innerHTML`, `dangerouslySetInnerHTML`)?
**Achado:** layout que quebra, estado vazio/erro ausente, ou XSS.

### acessibilidade
**Buscar:** botões, inputs, imagens, modais novos.
**Verificar:** input com label, imagem com `alt`, botão é `<button>` (não `div` clicável), foco no modal, contraste razoável.
**Achado:** elemento inacessível por teclado ou leitor de tela. `menor`.

### contrato-com-backend
**Buscar:** campo enviado/lido pelo JS.
**Verificar:** o backend aceita e devolve exatamente esses nomes e tipos? Mudou de um lado e não do outro?
**Achado:** campo que o backend ignora ou não devolve.
