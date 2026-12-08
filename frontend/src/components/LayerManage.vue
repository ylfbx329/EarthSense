<template>
  <div id="layer">
    <h2 class="title">图层管理</h2>
    <el-scrollbar v-if="layers.length > 0" class="scrollbar" mask>
      <el-tree
          :allow-drop="(_, __, type) => type !== 'inner'"
          :data="layers"
          :props="props"
          draggable
          node-key="id"
          @node-drop="handleDrop"
      >
        <template #default="{ node, data }">
          <div class="node">
            <el-button :icon="data.visible?View:Hide" class="button" link size="large" @click="view(data)"/>
            <el-image
                :src="get_full_url(data.thumbnail_url)"
                class="thumb"
                fit="contain"
                loading="lazy"
            />
            <el-text class="filename" truncated>{{ data.name }}</el-text>
            <el-button :icon="Setting" class="button" link size="large" type="info" @click="setting(data)"/>
            <el-button :icon="Delete" class="button" link size="large" type="danger" @click="remove(data.id)"/>
            <el-button :icon="FullScreen" class="button" link size="large" type="primary" @click="zoom_to(data)"/>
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
import {Delete, FullScreen, Hide, Setting, View} from "@element-plus/icons-vue";
import {onMounted} from "vue";
import {default_setting, get_layers, layer_settings, layers, update_layer} from "@/js/layer.ts";
import {tool_tab} from "@/js/tool.ts";
import {images} from "@/js/image.ts";
import {map} from "@/js/map.ts";

const props = {
  label: 'name',
}

async function handleDrop() {
  layers.value.forEach((layer, index) => {
    update_layer({
      id: layer.id,
      order: index,
    })
  })
}

async function view(layer) {
  await update_layer({
    id: layer.id,
    visible: !layer.visible,
  })
}

function setting(layer) {
  tool_tab.value = "layer"
  layer_settings.value = {...layer}
}

async function remove(layer_id) {
  layer_settings.value = {...default_setting}
  try {
    const response = await my_axios.delete("/layers/" + layer_id);
  } catch (error) {
    handleError(error);
  }
  await get_layers();
}

async function zoom_to(layer) {
  if (!layer.visible) {
    await update_layer({
      id: layer.id,
      visible: true,
    })
  }
  const [xmin, ymin, xmax, ymax] = images.value.find(image => image.id === layer.image_id).bounds
  map.value.fitBounds([
    [ymin, xmin],
    [ymax, xmax]
  ], {
    padding: [30, 30],
    animate: true,
    duration: 0.5,
  });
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