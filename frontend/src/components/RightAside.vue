<template>
  <div id="right_aside">
    <ToolPanel class="tool"/>
    <el-divider class="divider"/>
    <!--    <LayerManage class="layer"/>-->
  </div>
</template>

<script setup>
import ToolPanel from "@/components/ToolPanel.vue";
</script>

<style scoped>
#right_aside {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.tool,
.layer {
  flex: 1;
}

.divider {
  margin: 10px 0;
}
</style>