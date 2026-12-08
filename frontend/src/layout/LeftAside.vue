<template>
  <div id="left_aside">
    <DataManage class="data"/>
    <el-divider class="divider"/>
    <LayerManage class="layer"/>
  </div>
</template>

<script lang="ts" setup>
import DataManage from "@/components/DataManage.vue"
import LayerManage from "@/components/LayerManage.vue"
</script>

<style scoped>
#left_aside {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.data,
.layer {
  flex: 1;
}

.divider {
  margin: 10px 0;
}
</style>