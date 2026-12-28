---
layout: page
short_title: Ticket triage
tags_line: QLoRA, structured JSON
title: LLM support-ticket triage
description: Llama-3.2-3B with 4-bit QLoRA that turns a support ticket into structured JSON
importance: 4
category: work
github: https://github.com/smasoudrezvani/llm-ticket-triage
---

## The question

Can a small model learn to sort support tickets into a fixed JSON format while training only a small part of its weights?

## What I did

I fine-tuned Llama-3.2-3B with 4-bit QLoRA to return the category and priority of a ticket as JSON, checked against a schema. I tracked a LoRA rank ablation from r = 4 to 32 in Weights & Biases.

## Result {#results}

99% token accuracy on the evaluation set, with 24M of 3.2B parameters (0.75%) trained.

## What did not work

The data set is small, and the evaluation curves per epoch showed overfitting.

## Links

- [Code](https://github.com/smasoudrezvani/llm-ticket-triage)
