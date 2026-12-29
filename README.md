# A Marigold application

A starting point for applications on
[Marigold](https://github.com/bayinfosys/marigold): a small working
application, a test, and a workflow that publishes it for others to
install.

```
marigold-registry.toml        names your registry
my-application/
  marigold.toml               name, description, and how it runs
  models.yaml                 the models it needs
  main.py                     the code: an HTTP API
  README.md                   shown on its page in the registry
tests/                        tests, which are not part of the archive
.github/workflows/            tests every push, publishes every v* tag
```

## Start

1. Press **Use this template** on GitHub, and clone the repository it
   makes.
2. Choose a name for the application, in lower case with hyphens. Rename
   the folder `my-application` to it, and change `my-application`
   wherever it appears: `git grep my-application` lists the places.
3. Fill in `marigold-registry.toml`.
4. Replace this file with your own.

A repository can hold several applications, each in its own folder with
its own `marigold.toml`.

## Run it

With [Marigold](https://marigold.run/docs/getting-started.html)
installed and its platform started:

```sh
marigold application create my-application -o /tmp
marigold application install /tmp/my-application-local.tar.gz
marigold cache populate my-application
marigold application start my-application
```

`create` takes the application's folder. `cache populate` downloads the
models. Then:

```sh
curl -s http://localhost:8000/apps/my-application/api/summarise \
  -H 'Content-Type: application/json' \
  -d '{"text": "Marigold serves AI models on your own machine."}'
```

Its documentation is at
<http://localhost:8000/apps/my-application/api/docs>, and language
models find it as the tool `my-application__summarise` at
`http://localhost:8000/mcp`.

After changing the code, stop it with
`marigold application stop my-application` and run the four commands
again.

## Test it

```sh
pip install -r tests/requirements.txt
pytest
```

The tests need no platform and no models.

## Publish it

Once, in the repository's settings on GitHub:

1. **Pages**, Source: GitHub Actions.
2. **Environments**, `github-pages`, Deployment branches and tags: add a
   **tag** rule for `v*`.

The workflow fails until the first is done, including on the first push.
Then, for each release:

```sh
git tag v0.1.0
git push origin v0.1.0
```

Others install it from the address that GitHub Pages shows:

```sh
marigold registry add https://<owner>.github.io/<repository>/
marigold application install my-application
```

A domain of your own is optional. Set it under Pages, Custom domain,
and tick **Enforce HTTPS** before tagging, so that the commands on the
registry's page say `https`.

[Building](https://marigold.run/docs/building.html) and
[Publishing](https://marigold.run/docs/publishing.html) hold the rest.
