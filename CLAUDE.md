# CLAUDE.md — OBR 2026 (Resgate, Nível 2): os 4 modelos

Contexto para o Claude continuar este projeto. Cada robô tem o próprio CLAUDE.md com as decisões dele.

## O que é
O Murilo (aluno do Ensino Médio) projetou com o Claude 4 modelos de robô para as 4 equipes que o professor quer montar no colégio, todas no **Nível 2**: Robô 1 (kit da escola, Arduino), Robô 2 (material da lista de compras, ESP32), Robô 3 (dele e da dupla, ESP32-S3, sem câmera, teto R$ 400) e Robô 4 (Robô 3 + Raspberry Pi 5 com câmera). Sem código de competição (regra da OBR: o código é das equipes).

## Estrutura
- `00-regras/`: manuais oficiais (regras v1.1 julho/2026; arena v1.2), `RESUMO_REGRAS_2026.md`, `CONFORMIDADE.md` (rótulos PERMITIDO/PROIBIDO/AMBÍGUO/PRECISA CONFIRMAR e e-mail para obr.pratica@robocup.org.br). Páginas citadas = as impressas (a partir do Caderno Cinza, impressa = PDF + 3).
- `01-` a `04-`: um robô por pasta (README, MONTAGEM, ESTRATEGIA, LISTA, CALCULOS, eletrica/, 3d/, imagens/, codigo/LEIA-ME, especificacao.py, CLAUDE.md).
- `05-comum/`: `cad/` (geo, componentes, montagem, render, conferir, arena, pecas_comuns), `eletrica/` (placas, desenhos), `gerar_documentos.py [n]`, `gerar_tudo.py`.
- `06-codigo-2026/`: código da dupla de maio/junho 2026 (vem do GitHub); `rascunhos-maio-junho/` e `bibliotecas/` são locais (não vão para o repositório).
- `docs/` (no repositório): site do GitHub Pages para o professor.

## Fluxo
1. Mude cotas no bloco PARÂMETROS de `NN-*/3d/gerar_roboN.py` ou peças/pinos em `NN-*/especificacao.py`.
2. `python 05-comum/gerar_tudo.py` (os 4 geradores, depois os documentos, depois a imagem da família). O Robô 4 importa o gerador e a especificação do Robô 3.
3. Confira a saída: interferências, garra, câmera, raio de giro e tamanho.
4. Atualize os textos à mão (README/MONTAGEM/ESTRATEGIA não são gerados) e o site em `docs/`.

## Repositório e publicação
- GitHub: `murilo999-666/OBR-seguidor-de-linha`; o site sai de `main:/docs` pelo GitHub Pages.
- A pasta local **não é** um repositório git: o repositório é montado numa cópia separada (clone), para não mexer nos arquivos locais.
- Commits com o e-mail noreply do GitHub (`286759668+murilo999-666@users.noreply.github.com`), nunca o e-mail da escola. O push é o Murilo quem faz (`! git push`), pelo Git Credential Manager.
- **Não publicar:** a lista de compras da escola (PDF), `06-codigo-2026/rascunhos-maio-junho/` (inclui PDF e texto de terceiros), `06-codigo-2026/bibliotecas/` (bibliotecas de terceiros: o LEIA-ME lista de onde baixar), nomes da escola, da cidade, do professor e de colegas.

## Preferências do Murilo
- Código para microcontrolador sempre como sketch da **Arduino IDE**, nunca PlatformIO.
- Separar obrigatório de opcional e justificar com número; não vender opcional como requisito.
- Escrita em português, direta, com números e fontes.

## Pendências gerais
- Nada impresso nem testado; medidas "CONFERIR" em cada `3d/LEIA-ME.md`.
- Perguntas à OBR em `00-regras/CONFORMIDADE.md` (projeto compartilhado entre equipes, QTR/TCRT, prova de rádio desligado, circuito protegido, botão na calibração, reinício sem desligar).
- Confirmar com a escola o que está na lista de compras (step-down, rodas, pontes H) e o empréstimo para o Robô 3.
