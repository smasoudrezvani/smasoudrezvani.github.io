---
hero: video
layout: about
title: About
permalink: /
subtitle: ML Engineer | Data Scientist

profile:
  align: right
  image: prof_pic.jpg
  image_circular: true # crops the image to make it circular
  more_info: >
    <p>Amsterdam, Netherlands</p>
    <p>University of Amsterdam</p>

selected_papers: true # includes a list of papers marked as "selected={true}"
social: true # includes social icons at the bottom of the page

announcements:
  enabled: false # includes a list of news items
  scrollable: true # adds a vertical scroll bar if there are more than 3 news items
  limit: 5 # leave blank to include all the news in the `_news` folder

latest_posts:
  enabled: true
  scrollable: true # adds a vertical scroll bar if there are more than 3 new posts items
  limit: 3 # leave blank to include all the blog posts
---

I am **Masoud Rezvani** (Masoud Rezvaninejad), an ML Engineer with 5+ years in data, ~3 of them deploying and operating production ML systems. MSc in Data Science from the University of Amsterdam. Currently an **AI Engineer Intern at Talk360**; previously fraud-detection and pricing models at **Baly.iq** and **Snapp!** scoring \~200K trips/day (\~$500K/year prevented losses).

**What I'm building:**

- **[Learning-to-Rank News Recommender](https://github.com/smasoudrezvani/mind-ltr)** — hybrid BM25 + FAISS candidate generation into a LambdaMART ranker with MMR diversity; position-bias correction via IPW (+6% NDCG@10).
- **[LLM Support-Ticket Triage](https://github.com/smasoudrezvani/llm-ticket-triage)** — Llama-3.2-3B fine-tuned with 4-bit QLoRA for structured-JSON classification (99% eval token accuracy, 0.75% of params trained).
- **Production RAG at Talk360** — hybrid retrieval + cross-encoder reranking, 98% faithfulness, prompt-injection defenses.

Published in _Expert Systems with Applications_ (2025): **WDAE-GAN** for credit-card fraud detection ([DOI](https://doi.org/10.1016/j.eswa.2025.130078)).
