<template>
  <!-- Angkor Wat silhouette mark — used on the app bar / brand. -->
  <svg class="angkor-mark" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <!-- rising sun -->
    <circle cx="32" cy="44" r="15" fill="#ffd98a" opacity="0.55" />
    <circle cx="32" cy="44" r="9" fill="#ffe9c2" />
    <!-- temple silhouette -->
    <g fill="#fff7e6">
      <rect x="8" y="46" width="48" height="9" />
      <rect x="5" y="43" width="54" height="4" />
      <!-- outer left -->
      <g transform="translate(18,0)">
        <rect x="-3.5" y="37" width="7" height="9" />
        <polygon points="-3,37 3,37 0,25" />
      </g>
      <!-- inner left -->
      <g transform="translate(25,0)">
        <rect x="-4" y="33" width="8" height="13" />
        <rect x="-2.5" y="29" width="5" height="5" />
        <polygon points="-3,29 3,29 0,18" />
      </g>
      <!-- center tallest -->
      <g transform="translate(32,0)">
        <rect x="-5" y="30" width="10" height="16" />
        <rect x="-3.5" y="25" width="7" height="6" />
        <polygon points="-3,25 3,25 0,12" />
      </g>
      <!-- inner right -->
      <g transform="translate(39,0)">
        <rect x="-4" y="33" width="8" height="13" />
        <rect x="-2.5" y="29" width="5" height="5" />
        <polygon points="-3,29 3,29 0,18" />
      </g>
      <!-- outer right -->
      <g transform="translate(46,0)">
        <rect x="-3.5" y="37" width="7" height="9" />
        <polygon points="-3,37 3,37 0,25" />
      </g>
    </g>
  </svg>
</template>

<style scoped>
.angkor-mark {
  display: block;
  width: 78%;
  height: 78%;
  overflow: visible;
  filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.35));
}
</style>
