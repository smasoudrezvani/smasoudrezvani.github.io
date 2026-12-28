---
hero: video
layout: about
title: Home
seo_title: Masoud Rezvani | ML Engineer, LLM post-training
permalink: /
subtitle: ML Engineer working on LLM post-training and evaluation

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
  enabled: true # includes a list of news items
  scrollable: true # adds a vertical scroll bar if there are more than 3 news items
  limit: 5 # leave blank to include all the news in the `_news` folder

latest_posts:
  enabled: true
  scrollable: true # adds a vertical scroll bar if there are more than 3 new posts items
  limit: 3 # leave blank to include all the blog posts
---

I am Masoud Rezvani, an ML engineer with 5+ years in data. For about 3 of them I ran production ML at Snapp! and Baly: fraud models scoring about 200,000 trips a day and surge pricing in 10 cities. Now I work on LLM post-training. I trained a 3B model with supervised fine-tuning and GRPO for text-to-SQL, and I report every result with paired tests. MSc in Data Science, University of Amsterdam, with a thesis on the Muon optimizer.

Based in Amsterdam. Open to ML Engineer, Research Engineer and Applied Scientist roles.

**Selected work:**

- **[RL fine-tuning for text-to-SQL](/projects/text2sql-grpo/)**: LoRA SFT, then GRPO on Ministral 3 3B. Execution accuracy on BIRD dev went from 36.0% to 54.6% on 11 databases never seen in training.
- **[The Muon optimizer](/projects/muon/)** (MSc thesis, preprint in preparation): when does Muon beat AdamW, and why?
- **[Learning-to-rank news recommender](/projects/mind-ltr/)**: LambdaRank written from scratch and position-bias correction, which raised NDCG@10 from 0.745 to 0.802 in a controlled synthetic experiment.
- **[LLM support-ticket triage](/projects/ticket-triage/)**: Llama-3.2-3B with 4-bit QLoRA; 99% eval token accuracy with 0.75% of parameters trained.
- **Open source:** two bug-fix pull requests to vLLM under review: structured output with `choice` ([#75850](https://github.com/vllm-project/vllm/pull/75850)) and LoRA on Phi-3 and GPT-BigCode attention ([#77599](https://github.com/vllm-project/vllm/pull/77599)).
- **Paper:** [WDAE-GAN](https://doi.org/10.1016/j.eswa.2025.130078), a model for credit card fraud detection, in _Expert Systems with Applications_.
