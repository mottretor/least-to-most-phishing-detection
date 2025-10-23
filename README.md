# Least-to-most Phishing Detection

## Installation

Use the package manager pip to install needed packages.

```bash
pip install httpx
pip install openai
pip install google-genai
pip install tqdm
```
To use Ollama models, the [Ollama docker container](https://hub.docker.com/r/ollama/ollama) is used. Ensure to install desired models before use. This python code uses port 11434 for this but you may want to adjust the endpoint.
```python
# Endpoint
url = "http://localhost:11434/api/generate"
```

For GPT provide a gptkey.txt file in the home directory with your API key.

For Gemini, insert API key in the python file:
```python
os.environ["GEMINI_API_KEY"] = "Insert key here"
```

## Usage

Set the desired csv dataset in the global variables file. Note that the the url is should be found in a "url" field.
```python
DATASET = 'set dataset here'
```

```bash
python3 ollama.py
python3 gpt.py
python3 gemini.py
```

By default 5 URLs are processed. To run a larger dataset, input the desired number as command line argument.
```bash
python3 ollama.py 1000
```

To shuffle data, provide -s flag after desired number.
```bash
python3 ollama.py 1000 -s
```

## Customisation
Answer sensitivity can be set in the global variables file:
```python
LOWER_SENSE = 10
UPPER_SENSE = 90
```
