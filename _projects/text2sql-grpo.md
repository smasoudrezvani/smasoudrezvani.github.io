---
layout: page
short_title: Text-to-SQL
tags_line: SFT, GRPO, execution reward
title: RL fine-tuning for text-to-SQL
description: LoRA SFT, then GRPO on Ministral 3 3B, tested on databases never seen in training
importance: 1
category: work
github: https://github.com/smasoudrezvani/trl-text2sql-grpo
---

## The question

Can a small open model learn text-to-SQL with reinforcement learning on one GPU, and is the gain real?

## What I did

I trained Ministral 3 3B in two stages with LoRA: supervised fine-tuning (SFT), then GRPO with Hugging Face TRL and vLLM. The GRPO reward is a unit-tested execution match: the model's SQL has to return the same result as the reference query. I tested on BIRD dev, which uses 11 databases never seen in training.

## Result {#results}

| Model         | Execution accuracy on BIRD dev |
| ------------- | ------------------------------ |
| Base model    | 36.0%                          |
| SFT           | 52.8%                          |
| SFT then GRPO | 54.6%                          |

GRPO from the SFT model scored +1.8 points over SFT (McNemar p = 0.008, 95% CI +0.5 to +3.1; single run). Training and evaluation took about 17 GPU-hours on one GPU.

## What did not work

The trained models did not transfer to the revised BIRD Mini-Dev set. SFT scored 3.8% and SFT then GRPO 3.6%, against 9.0% for the base model. These questions are written in a different style. My best explanation is that training taught the model BIRD's own writing habits, which help on BIRD-style questions and hurt on the new style.

## Links

- [Code and full report](https://github.com/smasoudrezvani/trl-text2sql-grpo)
- [BIRD dev results, one record per question](https://huggingface.co/datasets/smasoudrezvani/trl-text2sql-grpo-bird-dev-results) (Hugging Face)
- [Proposal for a TRL example](https://github.com/huggingface/trl/issues/9044) (issue #9044, open)
