<template>
  <div id="right_aside">
    <ToolPanel class="tool"/>
  </div>
</template>

<script lang="ts" setup>
import ToolPanel from "@/components/ToolPanel.vue";
</script>

<style scoped>
#right_aside {
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>