<template>
  <div id="tool">
    <h2 class="title">工具面板</h2>
    <el-tabs v-model="tool_tab">
      <el-tab-pane label="图层设置" name="layer">
        <el-form v-if="layer_settings.image_id !== ''" :model="layer_settings" label-position="left">
          <el-text>图层：{{ layer_settings.name }}</el-text>
          <el-form-item label="波段">
            <el-checkbox-group v-model="layer_settings.bands">
              <el-checkbox v-for="i in images.find(image => image.id === layer_settings.image_id).band_count" :label="i" :value="i"/>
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
            <el-button type="primary" @click="update_setting(layer_settings)">确定</el-button>
            <el-button @click="layer_settings = {...default_setting}">取消</el-button>
          </el-form-item>
        </el-form>
        <el-empty v-else #description>
          <p>尚未选中图层</p>
          <p>请先从左侧数据资源中添加影像图层</p>
        </el-empty>
      </el-tab-pane>
      <el-tab-pane label="NDVI 计算" name="ndvi">
        NDVI
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import {tool_tab} from "@/js/tool.js";
import {default_setting, layer_settings, update_setting} from "@/js/layer.ts";
import {images} from "@/js/store.ts";
</script>

<style scoped>
.title {
  width: 100%;
  margin-bottom: 10px;
}
</style>
