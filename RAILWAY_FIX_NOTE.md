# Railway build fix

The previous build failed because `runtime.txt` pinned Python `3.11.9`, and Railway/mise could not verify GitHub artifact attestations for that old CPython artifact.

Fixed:

```txt
python-3.13.5
```

Deploy normally on Railway. The project is a worker bot, so having no public HTTP service is expected.
