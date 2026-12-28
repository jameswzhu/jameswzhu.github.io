---
layout: page
---

<div class="home-hero">
  <img src="/assets/img/Picture_of_Head.jpg" alt="Portrait of James Zhu" class="home-photo" width="240" height="240" />
  <div class="home-intro">
    <p class="home-role">Postdoctoral Researcher<br><span>Robotics &amp; Mechatronics Lab, University of Miami</span></p>
    <p class="home-focus">Robust control, learning, and social factors for robots in public environments.</p>
    <div class="home-links">
      <a class="button" href="/cv"><i class="fas fa-file-alt" aria-hidden="true"></i> CV</a>
      <a class="button button-outline" href="https://scholar.google.com/citations?user=lltvRaIAAAAJ"><i class="fas fa-graduation-cap" aria-hidden="true"></i> Google Scholar</a>
      <a class="button button-outline" href="mailto:jxz1636@miami.edu"><i class="fas fa-envelope" aria-hidden="true"></i> Email</a>
    </div>
  </div>
</div>

I am currently a postdoctoral researcher at the University of Miami, working with Dr. Pinhas Ben-Tzvi in the [Robotics & Mechatronics Lab](https://rmlab.org/). In September 2027, I will be starting as a Teaching Faculty member at the University of Massachusetts Amherst.
Previously, I was a postdoctoral researcher at [LAAS-CNRS](https://www.laas.fr/en/teams/ris/) in Toulouse, France. I received my MS and PhD from Carnegie Mellon in 2022 and 2024, respectively, and BE from Vanderbilt University in 2020.
During my PhD, I worked with Dr. Aaron Johnson in the [Robomechanics Lab](https://www.cmu.edu/me/robomechanicslab/) at Carnegie Mellon University.

<p class="home-cta"><a href="/research">See my research &rarr;</a></p>

<iframe src="map.html" title="Map of places I have studied and worked" width="100%" scrolling="no" loading="lazy" class="journey-map"></iframe>

<script>
  // Size the map iframe to its content so there's no clipped or empty space on any screen
  window.addEventListener('message', function (e) {
    if (e.data && e.data.type === 'journey-map-height') {
      var f = document.querySelector('.journey-map');
      if (f) f.style.height = Math.ceil(e.data.height) + 'px';
    }
  });
</script>
