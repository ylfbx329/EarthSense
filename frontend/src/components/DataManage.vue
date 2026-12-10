<template>
  <div id="data">
    <h2 class="title">数据管理</h2>
    <!--  数据上传  -->
    <el-button class="upload" type="primary" @click="uploda_dialog = true">
      上传遥感数据
      <el-icon class="el-icon--right">
        <Upload/>
      </el-icon>
    </el-button>
    <el-dialog
        v-model="uploda_dialog"
        title="上传遥感数据"
    >
      <el-upload
          :accept
          :http-request="upload"
          action="/images"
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
        <el-button @click="uploda_dialog = false">取消</el-button>
        <el-button type="primary" @click="uploda_dialog = false; get_image_list();">确定</el-button>
      </template>
    </el-dialog>

    <!-- 搜索 -->
    <el-form class="search" label-width="auto">
      <el-form-item>
        <el-input v-model="search_name" clearable placeholder="搜索影像名称"/>
      </el-form-item>
    </el-form>

    <!--  数据列表  -->
    <el-scrollbar v-if="show_images.length > 0" class="scrollbar" mask>
      <el-card v-for="(image, index) in show_images" body-class="card-body" class="card" shadow="hover">
        <div class="body">
          <el-image
              :initial-index="index"
              :preview-src-list="src_list"
              :src="my_axios.getUri({url: image.thumbnail_url})"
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
          <el-button @click="show_detail(image.id)">详情</el-button>
          <el-button @click="download(image.id)">导出</el-button>
          <el-button type="danger" @click="delete_image(image.id)">删除</el-button>
        </div>
      </el-card>
    </el-scrollbar>
    <el-empty v-else #description>
      <p>暂无遥感数据</p>
      <p>请先上传 GeoTIFF 文件</p>
    </el-empty>

    <!--  影像详情  -->
    <el-dialog v-model="detail_dialog" title="影像详情">
      <el-descriptions>
        <el-descriptions-item align="center" span="3">
          <el-image :src="my_axios.getUri({url: image_detail.thumbnail_url})" class="detail-image"/>
        </el-descriptions-item>
        <el-descriptions-item label="文件名">{{ image_detail.filename }}</el-descriptions-item>
        <el-descriptions-item label="文件格式">{{ image_detail.format }}</el-descriptions-item>
        <el-descriptions-item label="大小">{{ convert_size(image_detail.size) }}</el-descriptions-item>
        <el-descriptions-item label="尺寸">{{ image_detail.width }} × {{ image_detail.height }} × {{ image_detail.band_count }}</el-descriptions-item>
        <el-descriptions-item label="波段名">
          <el-tag v-for="name in image_detail.band_names">{{ name }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="数据类型">{{ image_detail.data_type }}</el-descriptions-item>
        <el-descriptions-item label="无效值">{{ image_detail.nodata }}</el-descriptions-item>
        <el-descriptions-item label="X 轴分辨率">{{ image_detail.x_resolution }}</el-descriptions-item>
        <el-descriptions-item label="Y 轴分辨率">{{ image_detail.y_resolution }}</el-descriptions-item>
        <el-descriptions-item label="边界">{{ image_detail.bounds }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ image_detail.create_time }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detail_dialog = false">取消</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script lang="ts" setup>
import {Upload, UploadFilled} from "@element-plus/icons-vue";
import {computed, onMounted, ref} from "vue";
import {my_axios} from "@/js/store.ts";
import {default_setting, get_layers, layer_settings} from "@/js/layer.ts";
import {tool_tab} from "@/js/tool.js";
import type {Image} from "@/js/type.ts";
import {get_image_list, images} from "@/js/image.ts";
import {type UploadRequestOptions} from "element-plus";

// 上传影像
// 上传弹窗显隐
const uploda_dialog = ref(false);
// 上传器接收文件类型
const accept = ".tif,.hdf,.jp2";

// 自实现上传函数，代替 el-plus 的自动上传，便于统一错误处理
async function upload(option: UploadRequestOptions) {
  const formData = new FormData();
  formData.append(option.filename, option.file, option.file.name)
  const response = await my_axios.postForm(option.action, formData, {
    onUploadProgress: (progressEvent) => {
      const evt = progressEvent.event
      evt.percent = (progressEvent.progress ?? 0) * 100
      option.onProgress(evt)
    },
  });
  return response.data
}

// 搜索
// 仅在前端筛选，不发请求
const search_name = ref("")
const show_images = computed(() => {
  const keyword = search_name.value.trim().toLowerCase()
  if (keyword)
    return images.value.filter(
        image => image.filename.toLowerCase().includes(keyword)
    )
  else
    return images.value
})

// 缩略图放大
let src_list = computed(() => {
  return show_images.value.map(
      image => my_axios.getUri({url: image.thumbnail_url})
  )
})

// 文件大小转换单位
function convert_size(size: number) {
  const unit = ["B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"];
  let num = 0;
  while (size >= 1000) {
    size /= 1000;
    num++;
  }
  return Number(size).toFixed(2) + " " + unit[num];
}

// 详情弹窗
const detail_dialog = ref(false)
const image_detail = ref({
  filename: "",
  format: "",
  size: 0,
  width: 0,
  height: 0,
  band_count: 0,
  band_names: [""],
  data_type: "",
  nodata: 0,
  x_resolution: 0,
  y_resolution: 0,
  bounds: [0],
  create_time: "",
  thumbnail_url: "",
})

async function show_detail(image_id: string) {
  const response = await my_axios.get(`/images/detail/${image_id}`)
  image_detail.value = response.data
  detail_dialog.value = true
}

async function add_layer(image: Image) {
  tool_tab.value = "layer"
  // ... 为展开运算符
  layer_settings.value = {
    ...default_setting,
    image_id: image.id,
    name: image.filename,
    bands: image.band_count < 3 ? [1] : [1, 2, 3],
  }
  const response = await my_axios.post("/layers", layer_settings.value)
  layer_settings.value.id = response.data // 补全设置，便于立刻更新设置
  await get_layers();
}

async function download(image_id: string) {
  window.location.href = my_axios.getUri({
    url: `/images/${image_id}`,
    params: {
      download: true
    }
  })
}

async function delete_image(image_id: string) {
  await my_axios.delete(`/images/${image_id}`);
  layer_settings.value = {...default_setting}
  await get_image_list();
  await get_layers();
}

onMounted(async () => {
  await get_image_list();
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

.detail-image {
  width: 256px;
}
</style>
