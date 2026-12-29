# Render deployment for the Dastak research demo

The [public service](https://dastak-order-review.onrender.com) passed its health, scoring, queue and insights checks on 2026-12-29. The [development log](DEVELOPMENT_LOG.md) records the manifest integrity fix.

## Build locally

The public repository includes the 13 required model and metadata files and
the compact ZIP lookup under deploy/. The image also includes the synthetic walkthrough CSV. Build from a clean checkout with Docker
Desktop in Linux mode. The Dockerfile preserves source paths for the model
integrity checks. Keep the prepared manifest byte-for-byte intact. Git attributes exempt that file from line-ending conversion. No local database, raw dataset or extra mounts are needed.

~~~powershell
docker build -f Dockerfile.render -t dastak:render .
~~~

To refresh the assets, run the following from the original development workspace.
Review the generated bundle before copying approved files into deploy/.

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe scripts/prepare_render.py
~~~

## Verify the image

Use an available local port. The container reads PORT and binds to 0.0.0.0.

~~~powershell
docker run --rm --memory 512m --memory-swap 512m -e PORT=10000 -p 127.0.0.1:8513:10000 dastak:render
~~~

Open http://127.0.0.1:8513 and follow the [demo walkthrough](REPORT/README.md).
A separate PowerShell window can check the server at
http://127.0.0.1:8513/_stcore/health. Stop the foreground test with Ctrl+C.

## Hosting

Connect the public Dastak repository to Render using the root render.yaml
Blueprint. The configuration selects a Free Docker web service and the
Streamlit health endpoint. For manual setup choose a Web Service from GitHub,
branch main, Dockerfile path ./Dockerfile.render and health path /_stcore/health.
Use the default PORT and leave the start command blank. Verify the public
URL with synthetic orders. See [Render Blueprints](https://render.com/docs/blueprint-spec)
and [free service limits](https://render.com/docs/free).

Free services sleep after 15 minutes of inactivity. Session queues can be
lost on restart. The 512 MB limit was tested with one synthetic session.
Concurrent sessions and large uploads need separate testing.

## Data attribution

The ZIP table is adapted from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce).
The transformation filters invalid coordinates and calculates medians by ZIP
prefix. The derived table is shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Keep the demo noncommercial and retain attribution and the license link.
The application code uses Apache 2.0. Use synthetic order inputs for public demos.
