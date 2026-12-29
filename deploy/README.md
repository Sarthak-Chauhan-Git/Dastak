# Public demo assets

The seven fitted pipelines and their metrics and manifests support local scoring.
The [hosted workspace](https://dastak-order-review.onrender.com) uses this bundle. The default model is the DAS-061 time and geography preview. See the
[validation report](../docs/REPORT/README.md) for results and limitations.
Only deserialize trusted joblib files.

The ZIP table is adapted from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce).
Dastak filters invalid coordinates and computes median latitude and longitude
per ZIP prefix. The table is distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Use the data for noncommercial purposes and preserve attribution and licensing
when sharing adaptations. The repository's Apache license covers the code.
