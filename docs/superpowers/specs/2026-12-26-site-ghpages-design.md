# Site no GitHub Pages com inferência no navegador

## Intenção

Demo pública do Job NER Extractor: a pessoa cola uma vaga e vê o que foi reconhecido, marcado no próprio texto. Roda sem servidor e o texto da vaga nunca sai do navegador.

## Objetivos

- Vaga marcada com marca-texto à esquerda, ficha com os dados à direita. No celular, uma embaixo da outra.
- Cada item da ficha destaca seu trecho na vaga e diz a origem: regra, dicionário ou modelo.
- Regex e ontologia respondem assim que a página carrega. O modelo só é baixado se a pessoa ativar.
- A mesma interface funciona localmente com o FastAPI.
- Push na `main` testa e publica.

## Fora do escopo

- Reescrever o pipeline em JavaScript ou mudar as regras de extração.
- Retreinar o modelo.

## Restrições

- GitHub Pages: só arquivos estáticos, site de até 1 GB.
- Pyodide não tem threads.
- Pages não envia cabeçalhos COOP/COEP, então o ONNX Runtime usa uma thread só.
- Checkpoint, datasets e modelos ficam fora do Git.

## Abordagens

1. **Tudo no navegador (escolhida).** Pyodide executa o pipeline Python existente e o ONNX Runtime Web executa o modelo. Gratuito e privado; o custo é o download na primeira visita.
2. **Pages + API hospedada.** Página leve, mas exige servidor pago ou que hiberna, e envia o texto da vaga para fora.
3. **Reescrever regras e ontologia em JavaScript.** Carregamento mais rápido, mas duas implementações para manter iguais.

## Decisões

- **Modelo:** publicado como Release com tag `model-*` contendo `model.safetensors`, `config.json`, `tokenizer.json` e `tokenizer_config.json`. O Actions converte para ONNX INT8, compara com o original e divide em partes de até 90 MB.
- **Sem Release, ou se a conversão falhar:** o site é publicado do mesmo jeito, sem o botão do modelo.
- **Posições:** o Python conta caracteres em code points e o JavaScript em UTF-16. A interface converte, para emojis não deslocarem as marcas.
- **Limite do modelo:** 256 tokens, igual ao Python. A interface avisa quando o texto passa disso.
