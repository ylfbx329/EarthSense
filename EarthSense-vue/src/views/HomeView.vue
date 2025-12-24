<template>
  <div id="homeView">
    <div id="map"></div>
  </div>
</template>
<script lang="ts" setup>
import L from 'leaflet'
import { onMounted } from 'vue'

onMounted(() => {
  const map = L.map('map').setView([45.714990716042735, 126.62676300590583], 16)
  L.tileLayer(
    'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    {
      maxZoom: 19,
      attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    },
  ).addTo(map)
  map.invalidateSize()
})
</script>

<style scoped>
#homeView {
  height: calc(100vh - 120px);
}

#map {
  height: 100%;
  width: 100%;
}
</style>
