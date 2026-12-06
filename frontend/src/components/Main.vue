<template>
  <div id="main">
    <div id="map"></div>
  </div>
</template>

<script setup>
import {LayerGroup, LayersControl, LeafletMap, TileLayer} from 'leaflet'

import 'leaflet/dist/leaflet.css'

import {onBeforeUnmount, onMounted, watch} from 'vue'
import {get_full_url, latitude, longitude, zoom} from "@/js/store.ts";
import {layers} from "@/js/layer.ts";

let map = undefined;
const imageLayers = new LayerGroup()
let layerControl = undefined

function initMap() {
  map = new LeafletMap("map", {
    // center: [39.907, 116.391], // 北京
    center: [45.71, 126.63],
    zoom: 7
  })
  // 添加底图
  const osm = new TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map)
  imageLayers.addTo(map)
  layerControl = new LayersControl(
      {'OpenStreetMap 底图': osm},
      {'影像数据': imageLayers},
  ).addTo(map)
  // 状态栏地图信息
  map.whenReady(get_mapinfo)
  map.on('pointermove', get_mapinfo)
  map.on('zoomend', () => zoom.value = map.getZoom())
}


function get_mapinfo(e) {
  const latlng = e.latlng ?? map.getCenter()

  latitude.value = Number(latlng.lat.toFixed(2))
  longitude.value = Number(latlng.lng.toFixed(2))
  zoom.value = map.getZoom()
}


function render_layer() {
  imageLayers.clearLayers()
  for (const layer of layers.value) {
    if (layer.visible === false)
      continue
    const url = get_full_url(`/layer/${layer.id}/{z}/{x}/{y}.png`)
    imageLayers.addLayer(new TileLayer(url))
  }
}

watch(layers, render_layer, {deep: true})

// 组件挂载
onMounted(() => {
  initMap();
  render_layer();
})

// 组件卸载时销毁地图
onBeforeUnmount(() => {
  map?.remove()
  map = null
})
</script>

<style scoped>
#main,
#map {
  height: 100%
}
</style>