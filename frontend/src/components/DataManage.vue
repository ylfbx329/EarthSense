<template>
  <div id="data">
    <h2 class="title">数据管理</h2>
    <!--  数据上传  -->
    <el-button class="upload" type="primary" @click="dialogVisible = true">
      上传遥感数据
      <el-icon class="el-icon--right">
        <Upload/>
      </el-icon>
    </el-button>
    <el-dialog
        v-model="dialogVisible"
        title="上传遥感数据"
    >
      <el-upload
          :accept
          :action
          :on-error="handleError"
          drag
          multiple
      >
        <el-icon class="el-icon--upload">
          <upload-filled/>
        </el-icon>
        <div class="el-upload__text">
          拖拽 GeoTIFF 文件至此处或 <em>点击选择文件</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            仅支持 {{ accept }} 文件
          </div>
        </template>
      </el-upload>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="dialogVisible = false; get_images();">确定</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 搜索 -->
    <el-form :model="form" class="search" label-width="auto">
      <el-form-item class="input">
        <el-input v-model="form.name" placeholder="搜索数据"/>
      </el-form-item>
    </el-form>

    <!--  数据列表  -->
    <el-scrollbar v-if="images.length > 0" class="scrollbar" mask>
      <el-card v-for="(image, index) in images" body-class="card-body" class="card" shadow="hover">
        <div class="body">
          <el-image
              :initial-index="index"
              :preview-src-list="src_list"
              :src="get_full_url(image.thumbnail_url)"
              class="thumb"
              fit="contain"
              hide-on-click-modal
              loading="lazy"
          />
          <div class="info">
            <el-text class="text filename" size="small" truncated>{{ image.filename }}</el-text>
            <el-text class="text" size="small">大小：{{ convert_size(image.size) }}</el-text>
            <el-text class="text" size="small">尺寸：{{ image.width }} × {{ image.height }} × {{ image.band_count }}</el-text>
            <el-text class="text" size="small">上传时间：{{ image.create_time }}</el-text>
          </div>
        </div>
        <el-divider class="divider"/>
        <div class="buttons">
          <el-button @click="add_layer(image)">添加到图层</el-button>
          <el-button>详情</el-button>
          <el-button>导出</el-button>
          <el-button type="danger" @click="delete_image(image.id)">删除</el-button>
        </div>
      </el-card>
    </el-scrollbar>
    <el-empty v-else #description>
      <p>暂无遥感数据</p>
      <p>请先上传 GeoTIFF 文件</p>
    </el-empty>
  </div>
</template>

<script lang="ts" setup>
import {Upload, UploadFilled} from "@element-plus/icons-vue";
import {computed, onMounted, ref} from "vue";
import {get_full_url, handleError, images, my_axios} from "@/js/store.ts";
import {default_setting, get_layers, layer_settings} from "@/js/layer.ts";
import {tool_tab} from "@/js/tool.js";
import type {Image} from "@/type.ts";

// 上传弹窗显隐
const dialogVisible = ref(false);

// 上传器设置
const accept = ".tif,.hdf,.jp2";
const action = get_full_url("/upload");

// 搜索
const form = ref({
  name: '',
})

let src_list = computed(() => {
  return images.value.map(
      image => get_full_url(image.thumbnail_url)
  )
})

async function get_images() {
  try {
    const response = await my_axios.get("/images");
    images.value = response.data;
    // console.log(images.value);
  } catch (error) {
    handleError(error);
  }
}

function convert_size(size: number) {
  const unit = ["B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"];
  let num = 0;
  while (size >= 1000) {
    size /= 1000;
    num++;
  }
  return Number(size.toFixed(2)) + " " + unit[num];
}

async function add_layer(image: Image) {
  tool_tab.value = "layer"
  // ... 为展开运算符
  layer_settings.value = {
    ...default_setting,
    image_id: image.id,
    band_count: image.band_count,
    name: image.filename,
    bands: image.band_count < 3 ? [1] : [1, 2, 3],
  }
  try {
    const response = await my_axios.post("/layer/create", layer_settings.value)
    layer_settings.value.id = response.data // 补全设置，便于立刻更新设置
  } catch (error) {
    handleError(error)
  }
  await get_layers();
}

async function delete_image(image_id: string) {
  try {
    const response = await my_axios.delete("/image/delete/" + image_id);
  } catch (error) {
    handleError(error);
  }
  await get_images();
}

onMounted(async () => {
  await get_images();
})
</script>

<style scoped>
#data,
.card .body .info {
  display: flex;
  flex-direction: column;
}

.upload {
  width: 100%;
  margin-bottom: 10px;
}

.search .input {
  margin-bottom: 5px;
}

.scrollbar {
  flex: 1;
}

:deep(.card-body) {
  padding: 10px;
}

.card .body {
  display: flex;
  gap: 10px;
}

.card .body .thumb {
  flex: 0 0 25%;
  aspect-ratio: 1 / 1
}

.card .body .info {
  flex: 1;
}

.filename {
  font-weight: 700;
}

.card .body .info .text {
  align-self: flex-start;
}

.card .divider {
  margin: 10px 0;
}

.card .buttons {
  display: flex;
  justify-content: space-evenly;
}
</style>
