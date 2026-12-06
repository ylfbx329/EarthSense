<template>
  <div id="layer">
    <h2 class="title">图层管理</h2>
    <el-scrollbar v-if="layers.length > 0" class="scrollbar" mask>
      <el-tree
          :allow-drop="(_, __, type) => type !== 'inner'"
          :data="layers"
          :props="props"
          draggable
      >
        <template #default="{ node, data }">
          <div class="node">
            <el-button :icon="View" class="button" link size="large" @click="view(data)"/>
            <el-image
                :src="get_full_url(data.thumbnail_url)"
                class="thumb"
                fit="contain"
                loading="lazy"
            />
            <el-text class="filename" truncated>{{ data.name }}</el-text>
            <el-button :icon="Setting" class="button" link size="large" type="info" @click="setting(data)"/>
            <el-button :icon="Delete" class="button" link size="large" type="danger" @click="remove(data.id)"/>
            <el-button :icon="FullScreen" class="button" link size="large" type="primary" @click="fullScreen(data)"/>
          </div>
        </template>
      </el-tree>
    </el-scrollbar>
    <el-empty v-else #description>
      <p>暂无遥感数据</p>
      <p>请先上传 GeoTIFF 文件</p>
    </el-empty>

  </div>
</template>
<script setup>
import {get_full_url, handleError, my_axios} from "@/js/store.ts"
import {Delete, FullScreen, Setting, View} from "@element-plus/icons-vue";
import {onMounted} from "vue";
import {default_setting, get_layers, layer_settings, layers, update_setting} from "@/js/layer.ts";
import {tool_tab} from "@/js/tool.js";

const props = {
  label: 'name',
}

async function view(layer) {
  console.log(layer);
  await update_setting({
    id: layer.id,
    visible: !layer.visible,
  })
}

function setting(layer) {
  tool_tab.value = "layer"
  layer_settings.value = layer
}

async function remove(layer_id) {
  layer_settings.value = {...default_setting}
  try {
    const response = await my_axios.delete("/layer/delete/" + layer_id);
  } catch (error) {
    handleError(error);
  }
  await get_layers();
}

function fullScreen(data) {


}

onMounted(async () => {
  await get_layers();
})
</script>
<style scoped>
#layer {
  display: flex;
  flex-direction: column;
}

.scrollbar {
  flex: 1;
}

.node {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 5px 15px;
}

.node .thumb {
  flex: 0 0 40px;
  aspect-ratio: 1 / 1;
}

.node .filename {
  flex: 1;
}

.node .button {
  margin: 0;
}
</style>