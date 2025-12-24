<template>
  <div id="imageView">
    <!-- 查询表单 -->
    <div id="form">
      <el-card shadow="never">
        <el-form ref="form_ref" :inline="true" :model="form" class="demo-form-inline">
          <el-form-item prop="satellite_type">
            <el-select
              v-model="form.query.satellite_type"
              clearable
              multiple
              placeholder="卫星类型"
            >
              <el-option
                v-for="item in satellite_types"
                :key="item.id"
                :label="item.name"
                :value="item.name"
              />
            </el-select>
          </el-form-item>
          <el-form-item prop="product_id">
            <el-input v-model="form.query.product_id" placeholder="卫星产品ID号" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="on_submit">查询</el-button>
            <el-button @click="reset_form(form_ref)">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- 图片卡片 -->
    <div id="images">
      <div v-if="image_page?.items?.length" class="images-grid">
        <el-card
          v-for="image in image_page.items"
          :key="image.id"
          body-class="card-body"
          class="grid-content ep-bg-purple-dark"
          header-class="card-header"
        >
          <template #header>
            <el-text class="mx-1" size="large" truncated>{{ image.product_id }}</el-text>
            <el-tag type="primary">
              <el-text class="mx-1" size="large" type="primary"
                >{{ image.satellite_type_name }}
              </el-text>
            </el-tag>
          </template>
          <el-image :src="image.quicklook_url" class="quicklook" fit="contain" />
          <template #footer>Footer content</template>
        </el-card>
      </div>
      <el-card v-else>
        <el-text class="mx-1" size="large">暂无相关产品</el-text>
      </el-card>
    </div>

    <!-- 分页控件 -->
    <div id="pagination">
      <el-pagination
        v-model:current-page="form.page"
        v-model:page-size="form.size"
        :page-sizes="[20, 30, 40, 50]"
        :total="image_page.total"
        background
        layout="sizes, prev, pager, next"
        @size-change="size_change"
        @current-change="current_change"
      />
    </div>
  </div>
</template>

<script lang="ts" setup>
import { onMounted, reactive, ref } from 'vue'
import { type FormInstance } from 'element-plus'
import {
  get_images,
  get_satellite_types,
  type Image,
  type ImageReq,
  type ImageResp,
  type SatelliteTypeResp,
} from '@/api/image.ts'

const satellite_types = ref<SatelliteTypeResp[]>([])
const image_page = ref<ImageResp>({
  items: [],
  page: 1,
  pages: 1,
  size: 50,
  total: 1,
})

const form_ref = ref<FormInstance>()
const form = reactive<ImageReq>({
  query: {
    product_id: '',
    satellite_type: [],
  },
  page: 1,
  size: 50,
})

const load_satellite_types = () => {
  get_satellite_types().then((res) => {
    res.data.forEach((item: SatelliteTypeResp) => {
      satellite_types.value.push(item)
    })
  })
}

const load_images = (form: ImageReq) => {
  get_images(form).then((res) => {
    // 没招了，代理无效，手动改成后端地址
    res.data.items.forEach((item: Image) => {
      item.quicklook_url = import.meta.env.VITE_BACKEND_ORIGIN + item.quicklook_url
    })
    image_page.value = res.data
  })
}

const on_submit = () => {
  load_images(form)
}

const reset_form = (formEl: FormInstance | undefined) => {
  if (!formEl) return
  formEl.resetFields()
}

const size_change = (page_size: number) => {
  form.page = 1
  form.size = page_size
  load_images(form)
}

const current_change = (current_page: number) => {
  form.page = current_page
  load_images(form)
}

onMounted(() => {
  load_satellite_types()
  load_images(form)
})
</script>

<style scoped>
#form,
#images,
#pagination {
  margin: 20px 0;
}

#form .el-form-item {
  margin-bottom: 0;
}

#form .el-form-item {
  width: 300px;
}

#images .images-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 20px;
}

#images .el-card :deep(.card-header) {
  display: flex;
  justify-content: space-between;
}

#images .el-card :deep(.card-body) {
  display: flex;
  justify-content: center;
}

.quicklook {
  width: 100%;
  aspect-ratio: 1 / 1;
}

#pagination {
  display: flex;
  justify-content: center;
}
</style>
