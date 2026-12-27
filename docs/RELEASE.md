# Critérios de liberação

## Escopo

Os critérios de publicação do plugin 2.0.0 cobrem a distribuição Windows x64, o runtime local e o fluxo de tutoriais em PT-BR com Dora e Alex.

### Como identificar a prévia instalada?

Na [instalação por usuário](DESKTOP.md) do **Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters**, o comando `info` indica `3.0.0-preview` e os caminhos ativos. O [instalador](../desktop/install.py) usa o SHA-256 do manifesto do código como identificador local em `release.txt`. Registre esse identificador separadamente do commit de origem e da tag pública `v2.0.0`. Atualizar a skill local não publica uma versão no GitHub.

O [Studio 3.0.0](STUDIO.md) está em prévia no checkout. O [empacotador](../tools/package_release.py) obtém a versão do manifesto do plugin e inclui os arquivos rastreados de `HEAD`, inclusive o Studio quando presente. O nome do ZIP pode, portanto, repetir o da versão 2.0.0 com conteúdo diferente. Para inspeção local, use uma árvore limpa e `python tools/package_release.py --output PASTA_NOVA`. Preserve o ZIP e a tag históricos.

O [workflow](../.github/workflows/test.yml) separa a conferência documental e os testes do lançador em Ubuntu do teste do runtime em Windows. Se o job do Windows tiver sido pulado, execute o despacho manual na revisão candidata. Esses jobs não exercitam o render neural em CUDA nem publicam uma release.

## Versão 2.0.0

A publicação exige os dois jobs de Windows validation aprovados na revisão entregue, inclusive instalação isolada, captura, síntese das duas vozes, reparo e rollback. Compare o SHA da tag e do manifesto, valide cada arquivo e os hashes baixados. Interrompa se houver divergência, teste obrigatório omitido ou dado privado no pacote. As notas da release registram os resultados específicos da revisão. A distribuição inclui código e documentação. Os vídeos de teste ficam fora do pacote. As aprovações de áudio da versão anterior permanecem restritas aos hashes históricos.

Para voltar à 1.0.0, preserve as saídas, escolha o plugin da tag anterior e use o runtime compatível em destino próprio. O rollback do instalador troca a geração do runtime, sem reverter o código do plugin ou converter os manifestos. Confira o diagnóstico e execute o autoteste antes de voltar a usar a instalação. Se houver falha após a publicação, sinalize a versão afetada e publique uma correção com nova tag.

## Gate para 1.0.0

- Testes de distribuição e pipeline aprovados no commit exato.
- Instalação independente e teste fictício completo de ambas as vozes aprovados no commit exato.
- Recursos necessários contidos no plugin instalado, sem caminhos particulares ou checkout adicional.
- Dependências Python com versões/hashes e npm com lock/integrity; downloads diretos fixados por hash. Python gerenciado e Chromium ainda usam a cadeia de download de uv/Playwright: não alegar hash-lock completo dessa cadeia.
- Diagnóstico, reparo versionado, rollback verificado e desinstalação recuperável testados.
- Pacote apenas de arquivos rastreados, sem modelos, executáveis, credenciais ou dados do projeto original; SHA256SUMS e manifesto por arquivo.
- Revisão visual dos exemplos e confirmação humana de audição Dora/Alex, vinculadas aos hashes registrados em `VALIDATION.md`.
- Versão da integração testada e limites documentados. Publicação no diretório universal, assinatura Authenticode e outros sistemas são canais/compatibilidades separados, não condições ficticiamente concluídas.

Não promover a candidata se qualquer gate relevante falhar. Revisões de voz devem registrar o hash do vídeo aprovado; qualquer alteração posterior no vídeo invalida essa aprovação. Uma atualização de componentes requer novos testes.

## Que evidências guardar para outra versão?

| Verificação | Evidência mínima |
|---|---|
| Revisão | SHA da tag, árvore limpa e link para a execução de [Windows validation](../.github/workflows/test.yml) no mesmo SHA. PR e push validam documentação. Despacho manual executa também o Windows. |
| Instalação | Destino novo, resultado do diagnóstico, caminho de geração antes e depois do reparo, rollback e teste de arquivo recuperável. |
| Mídia | Por voz, MP4 e SHA-256, QA, legendas, revisão do último estado e registro do que foi efetivamente ouvido. |
| Distribuição | Em checkout limpo, execute `python tools/package_release.py`. Compare entradas do ZIP com FILES.json e o hash do ZIP com SHA256SUMS.txt. Inclua os [avisos](../THIRD_PARTY.md). |

Registre a decisão sobre cada risco aberto na [auditoria](AUDITORIA.md). Um novo pacote que inclua estes guias terá conteúdo diferente do ZIP histórico. Mantenha separados os resultados por revisão.

Consulte os [testes de regressão e resultados locais](CORRECOES.md). Antes de uma nova versão, revise a mudança de caminho de saída com os consumidores e repita os testes sobre o SHA de publicação.
