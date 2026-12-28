---
layout: page
short_title: Learning to rank
tags_line: LambdaRank, position bias
title: Learning-to-rank news recommender
description: LambdaRank from scratch and position-bias correction, tested against a simulator with known relevance
importance: 3
category: work
github: https://github.com/smasoudrezvani/mind-ltr
---

## The question

Users click what is shown at the top. Can a ranker trained on such clicks still learn what is relevant?

## What I did

I wrote the ranking metrics (NDCG, MRR, MAP, recall) and the LambdaRank gradients from scratch, with unit tests, and used the gradients as a custom objective in LightGBM. I built a click simulator where the true relevance is known, then trained on its biased clicks with and without inverse-propensity weighting (IPW). For the Microsoft MIND news dataset I have parsers, an exploratory analysis and user features.

## Result {#results}

| Model                  | NDCG@10 against true relevance |
| ---------------------- | ------------------------------ |
| Pointwise, raw clicks  | about 0.755                    |
| LambdaMART, raw clicks | about 0.745                    |
| LambdaMART with IPW    | about 0.802                    |

These numbers come from a controlled synthetic experiment, not from MIND.

## What did not work

On raw clicks with yes or no labels, LambdaMART did not beat the simpler pointwise model. Candidate retrieval, ranking on the real MIND data and the serving API are planned and not built yet.

## Links

- [Code](https://github.com/smasoudrezvani/mind-ltr)
