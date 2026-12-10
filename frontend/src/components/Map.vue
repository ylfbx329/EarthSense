<template>
  <div id="main">
    <div id="map" ref="map-div"></div>
  </div>
</template>

<script setup>
import {LayerGroup, LayersControl, LeafletMap, TileLayer} from 'leaflet'
import {onBeforeUnmount, onMounted, useTemplateRef, watch} from 'vue'
import {my_axios,} from "@/js/store.ts";
import {layers} from "@/js/layer.ts";
import {latitude, longitude, map, zoom} from "@/js/map.ts";

const map_div = useTemplateRef('map-div')
const imageLayers = new LayerGroup()
let layerControl = undefined

function initMap() {
  map.value = new LeafletMap(map_div.value, {
    // center: [39.907, 116.391], // 北京
    center: [45.71, 126.63], // 成栋
    zoom: 7
  })
  // 添加底图
  const osm = new TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map.value)
  imageLayers.addTo(map.value)
  layerControl = new LayersControl(
      {'OpenStreetMap 底图': osm},
      {'影像数据': imageLayers},
  ).addTo(map.value)
  // 状态栏地图信息
  map.value.whenReady(get_mapinfo)
  map.value.on('pointermove', get_mapinfo)
  map.value.on('zoomend', () => zoom.value = map.value.getZoom())
}


function get_mapinfo(e) {
  const latlng = e.latlng ?? map.value.getCenter()

  latitude.value = Number(latlng.lat.toFixed(2))
  longitude.value = Number(latlng.lng.toFixed(2))
  zoom.value = map.value.getZoom()
}


function render_layer() {
  imageLayers.clearLayers()
  for (let i = layers.value.length - 1; i >= 0; i--) {
    const layer = layers.value[i]
    if (layer.visible === false)
      continue
    const url = my_axios.getUri({
      url: `/layers/${layer.id}/{z}/{x}/{y}.png`,
      params: {
        v: layer.config_hash
      }
    })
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
  map.value?.remove()
  map.value = null
})
</script>

<style scoped>
#main,
#map {
  height: 100%
}
</style>