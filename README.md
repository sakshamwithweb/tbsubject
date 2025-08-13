# Text Behind Subject (TBS)

Hey! For the past two weeks, I’ve been building **TBS**, using AI to create cool video effects like putting text behind a subject by making the background transparent.

It’s built on top of [RobustVideoMatting (RVM)](https://github.com/PeterL1n/RobustVideoMatting) and supports CPU, GPU, and even browser execution (see [tfjs branch](https://github.com/PeterL1n/RobustVideoMatting/tree/tfjs)).

---
I’m pausing TBS for now to focus on my main mega project, but here’s how you can try it out ;)

1. **Clone repo & install dependencies:**

   ```bash
   git clone <repo-url>
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Install & start Redis:**

   ```bash
   sudo apt install redis-server
   sudo systemctl enable redis-server
   sudo systemctl start redis-server
   ```

3. **Configure `.env`** (set `API_KEY` and others)

4. **Start backend:**

   ```bash
   celery -A celery_app.celery_app worker --loglevel=info -Q video_processing
   uvicorn main:app --reload
   ```

---

## Usage

* POST `/process` with your API key to start video processing.
* GET `/status/{task_id}` to check progress.
* When done, download the video with a transparent background for use in frontend effects.

---

## Frontend Demo

Serve the demo with:

```bash
cd frontend
npx serve .
```

Open the page in your browser to test the text-behind-subject effect.

---

## Notes

* Follow `setup.md` for detailed CPU setup.
* GPU setup requires installing CUDA drivers and PyTorch with GPU support, ask the AI to support GPU.

---

Contributions welcome! Feel free to fork and improve.