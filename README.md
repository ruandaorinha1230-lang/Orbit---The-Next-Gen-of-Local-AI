# Orbit

Orbit é a base de uma assistente local derivada em parte da Aurora. O objetivo é
manter o processamento no computador e construir uma aplicação em português
brasileiro, com políticas de confirmação explícitas e memória local.

> Este repositório está em scaffold. Ainda não há interface funcional, síntese
> ou reconhecimento de voz, integração com modelos, nem cliente Ollama.

## Ambiente-alvo

Fedora 45, KDE Plasma 6.8 e Wayland. Esse alvo está documentado, mas ainda não
foi verificado executando a aplicação nesse ambiente.

## Escopo

O projeto não inclui pesquisa web nem Android. O scaffold contém apenas módulos
Python locais e uma pasta reservada para QML; não acessa serviços externos.

## Desenvolvimento

Requer Python 3.12. Para configurar um ambiente virtual e executar os testes:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
.venv/bin/python -m pytest
```

Consulte `AGENTS.md` e `.github/copilot-instructions.md` antes de contribuir.

## Licença e origem

O projeto é distribuído sob GPL-3.0-only. Consulte `LICENSE` e `NOTICE.md`.
Arquivos derivados da Aurora identificam sua origem e licença individualmente.
