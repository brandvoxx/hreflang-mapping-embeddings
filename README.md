# Hreflang Mapping with Embeddings

A Streamlit app that matches equivalent pages across locales by comparing page embeddings. Use it to build or audit hreflang mappings when URLs differ between language versions.

## Input

One CSV or Excel file with Locale, URL and Embedding columns. Embeddings come from Screaming Frog > Bulk Export > AI tab. You can change the three column names in the sidebar.

## Settings

- **Source locale**: `en-US` by default. Every other locale is matched to it.
- **Top K suggestions per target locale**: 2 by default
- **Minimum cosine similarity**: 0 by default, which shows all matches

## Output

A table of matches with `source_locale`, `source_url`, `target_locale`, `target_url`, `rank`, `cosine_similarity` and `mutual_top1`, plus CSV downloads.

Filter to `mutual_top1 = TRUE` for the highest confidence suggestions. These are pages where both locales rank each other as the best match.

## Run it

```bash
pip install -r requirements.txt
streamlit run uc-6-hreflang.py
```

## Related apps

- [Internal Linking with Embeddings](https://github.com/brandvoxx/internal-linking-embeddings)
- [Keyword Mapping with Embeddings](https://github.com/brandvoxx/keyword-mapping-embeddings)
- [Content Clustering with Embeddings](https://github.com/brandvoxx/content-clustering-embeddings)
- [Hreflang Mapping with Embeddings](https://github.com/brandvoxx/hreflang-mapping-embeddings)
- [SF Semantic Analyzer](https://github.com/brandvoxx/sf-semantic-analyzer)

## License

MIT. See [LICENSE](LICENSE).
