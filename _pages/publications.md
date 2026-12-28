---
hero: terrain
layout: page
permalink: /publications/
title: Research
description: Papers and thesis.
nav: true
nav_order: 1
---

<!-- _pages/publications.md -->

<!-- Bibsearch Feature -->

{% include bib_search.liquid %}

<div class="publications">

<h2 class="bibliography">Papers</h2>
{% bibliography --group_by none --query @article %}

<h2 class="bibliography">Thesis</h2>
{% bibliography --group_by none --query @mastersthesis %}

</div>
