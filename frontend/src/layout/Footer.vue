<template>
  <div id="footer">
    <div>经度：{{ longitude }}</div>
    <div>纬度：{{ latitude }}</div>
    <div>缩放等级：{{ zoom }}</div>
  </div>
</template>

<script lang="ts" setup>
import {latitude, longitude, zoom} from "@/js/map";
</script>

<style scoped>
#footer {
  display: flex;
  gap: 10px;
}

#footer:first-child {
  margin-left: 500px;
}

#footer div {
  width: 100px;
}
</style>