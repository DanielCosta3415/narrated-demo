# Liberação do Narrated Demo Studio

## Versão 3.1.0

**Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters** reúne o plugin, o Studio e a [skill global](DESKTOP.md) para Windows x64. Captura, montagem e vozes Kokoro originais integram o núcleo. Foto, clonagem, sincronização e animação neural são opcionais e experimentais. Testes sintéticos não comprovam fidelidade humana.

1. Confira a árvore limpa, a versão do manifesto e o SHA de main. Exija documentação e runtime isolado aprovados no GitHub Actions para essa revisão. Verifique separadamente a regressão local, inclusive o perfil GPU quando disponível.
2. Confira mapas Archify, revisão independente, procedência e limites de redistribuição. Não inclua referências privadas, pesos, runtimes ou vídeos de ensaio.
3. Execute `python tools/package_release.py --output PASTA_NOVA`. Confira os arquivos do ZIP contra HEAD e FILES.json, o hash do ZIP contra SHA256SUMS.txt e a instalação isolada. Preserve a versão anterior.
4. Publique v3.1.0 no mesmo SHA e confira novamente os três downloads. O hash indica integridade e não constitui assinatura.
5. Atualize a skill com o pacote conferido. Registre separadamente o SHA do Git e o identificador local de release.txt. Confira info e doctor. Em caso de regressão, restaure a instalação anterior conforme o [guia Desktop](DESKTOP.md) e preserve a tag publicada para diagnóstico.

Para recuperar o código anterior, consulte a [release 3.0.0](https://github.com/DanielCosta3415/narrated-demo/releases/tag/v3.0.0). Os ativos compartilhados exigem recuperação própria.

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
