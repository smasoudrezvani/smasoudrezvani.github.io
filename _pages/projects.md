---
hero: projects
layout: page
title: Projects
permalink: /projects/
description: The work behind the home page, one page each.
nav: true
nav_order: 2
---

<!-- pages/projects.md -->
<div class="projects">
  <ul class="post-list">
    {% assign sorted_projects = site.projects | sort: "importance" %}
    {% for project in sorted_projects %}
      <li>
        <h3><a class="post-title" href="{{ project.url | relative_url }}">{{ project.title }}</a></h3>
        <p>{{ project.description }}</p>
      </li>
    {% endfor %}
  </ul>
</div>
