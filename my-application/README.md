# my-application

Summarises a text in a few sentences.

```sh
curl -s http://localhost:8000/apps/my-application/api/summarise \
  -H 'Content-Type: application/json' \
  -d '{"text": "..."}'
```

The first request takes longest, because the model has to load.
