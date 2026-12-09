<template>
  <div id="tool">
    <h2 class="title">工具面板</h2>
    <el-tabs v-model="tool_tab">
      <!--   图层设置   -->
      <el-tab-pane label="图层设置" name="layer">
        <el-form v-if="layer_settings.image_id !== ''" :model="layer_settings" label-position="left">
          <el-text>图层：{{ layer_settings.name }}</el-text>
          <el-form-item label="波段">
            <el-checkbox-group v-model="layer_settings.bands">
              <el-checkbox v-for="(band_name, index) in images.find(image => image.id === layer_settings.image_id)?.band_names" :label="band_name" :value="index + 1"/>
            </el-checkbox-group>
          </el-form-item>
          <el-form-item label="拉伸方式">
            <el-select v-model="layer_settings.stretch_type" placeholder="请选择拉伸方式">
              <el-option label="最优拉伸" value="optim_linear"/>
              <el-option label="线性百分比拉伸" value="linear_percent"/>
            </el-select>
          </el-form-item>
          <el-form-item v-if="layer_settings.stretch_type === 'linear_percent'" label="拉伸范围（0-100%）">
            <el-input-number v-model="layer_settings.stretch_range" :max="100" :min="0" step-strictly/>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="update_layer(layer_settings)">确定</el-button>
            <el-button @click="layer_settings = {...default_setting}">取消</el-button>
          </el-form-item>
        </el-form>
        <el-empty v-else #description>
          <p>尚未选中图层</p>
          <p>请先从左侧数据资源中添加影像图层</p>
        </el-empty>
      </el-tab-pane>

      <!--   NDVI   -->
      <el-tab-pane label="NDVI 计算" name="ndvi">
        <el-form :model="ndvi_setting" label-position="left">
          <el-form-item label="红光波段">
            <el-cascader
                v-model="ndvi_setting.red"
                :options="ndvi_data"
                :props="ndvi_props"
                clearable
            />
          </el-form-item>
          <el-form-item label="近红外波段">
            <el-cascader
                v-model="ndvi_setting.nir"
                :options="ndvi_data"
                :props="ndvi_props"
                clearable
            />
          </el-form-item>
          <el-form-item label="结果文件名称">
            <div class="filename">
              <el-input v-model="ndvi_setting.filename" class="input" placeholder="（可选）默认为 NDVI_时间戳"/>
              <el-text class="text">.tif</el-text>
            </div>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="create_ndvi(ndvi_setting)">确定</el-button>
            <el-button @click="ndvi_setting = {...default_ndvi_setting}">取消</el-button>
          </el-form-item>
        </el-form>
        <el-alert
            description="Landsat 8/9 为 4 和 5，Landsat 4–7 为 3 和 4，Sentinel-2 为 B04 和 B08，MOD09 系列为 b01 和 b02"
            show-icon
            title="波段选择提示"
        />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script lang="ts" setup>
import {tool_tab} from "@/js/tool.ts";
import {default_setting, layer_settings, update_layer} from "@/js/layer.ts";
import {my_axios} from "@/js/store.ts";
import {computed, ref} from "vue";
import {get_image_list, images} from "@/js/image.ts";
import type {Image} from "@/js/type.ts";

const ndvi_props = {
  expandTrigger: "hover",
  label: "name",
  children: "band_name",
}

const default_ndvi_setting = {
  red: "",
  nir: "",
  filename: "ndvi_" + Date.now()
}

const ndvi_data = computed(() => {
  return images.value.map((image: Image) => ({
    name: image.filename,
    value: image.id,
    band_name: image.band_names.map((name, index) => ({
      name: name,
      value: index
    }))
  }))
})

const ndvi_setting = ref({...default_ndvi_setting})

async function create_ndvi(setting: any) {
  const data = {
    red_image_id: setting.red[0],
    nir_image_id: setting.nir[0],
    red: setting.red[1] + 1,
    nir: setting.nir[1] + 1,
    filename: setting.filename + ".tif",
  }
  await my_axios.post("/tool/ndvi", data)
  await get_image_list();
}
</script>

<style scoped>
.filename {
  display: flex;
  gap: 5px;
  width: 100%;
}

.filename .text {
  flex-basis: 40%;
}
</style>
