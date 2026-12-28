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
  enabled: false # merged into Selected work; includes a list of news items
  scrollable: true # adds a vertical scroll bar if there are more than 3 news items
  limit: 5 # leave blank to include all the news in the `_news` folder

latest_posts:
  enabled: true
  scrollable: true # adds a vertical scroll bar if there are more than 3 new posts items
  limit: 3 # leave blank to include all the blog posts
---

{% unless site.data.hero.enabled %}
I am Masoud Rezvani. I have spent 5+ years as a data scientist and ML engineer, and now I want to work on large language models: post-training with reinforcement learning, evaluation, and inference and serving. MSc in Data Science, University of Amsterdam.

{{ site.data.hero.status }}
{% endunless %}

**Selected work:**

- **Open source, vLLM** (2026): two bug-fix pull requests under review, on structured output with `choice` ([#75850](https://github.com/vllm-project/vllm/pull/75850)) and LoRA on Phi-3 and GPT-BigCode attention ([#77599](https://github.com/vllm-project/vllm/pull/77599)).
- **[RL fine-tuning for text-to-SQL](/projects/text2sql-grpo/)** (Dec 2026): LoRA SFT, then GRPO on Ministral 3 3B. Execution accuracy on BIRD dev went from 36.0% to 54.6% on 11 databases never seen in training. Proposed as a Hugging Face TRL example ([issue #9044](https://github.com/huggingface/trl/issues/9044)).
- **[Text-to-SQL evaluation of Mistral models](https://github.com/smasoudrezvani/mistral-text2sql-cookbook)** (Nov 2026): execution accuracy on BIRD mini-dev. Proposed for the Mistral cookbook ([issue #446](https://github.com/mistralai/cookbook/issues/446), [pull request #454](https://github.com/mistralai/cookbook/pull/454), open).
- **[The Muon optimizer](/projects/muon/)** (MSc thesis, preprint in preparation): when does Muon beat AdamW, and why?
- **[Learning-to-rank news recommender](/projects/mind-ltr/)**: LambdaRank written from scratch and position-bias correction, which raised NDCG@10 from 0.745 to 0.802 in a controlled synthetic experiment.
- **[LLM support-ticket triage](/projects/ticket-triage/)**: Llama-3.2-3B with 4-bit QLoRA; 99% eval token accuracy with 0.75% of parameters trained.
- **Paper** (2025): [WDAE-GAN](https://doi.org/10.1016/j.eswa.2025.130078), a model for credit card fraud detection, in _Expert Systems with Applications_.
