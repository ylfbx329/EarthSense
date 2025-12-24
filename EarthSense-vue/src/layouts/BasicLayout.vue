<template>
  <div id="basicLayout">
    <div class="common-layout">
      <el-container>
        <el-header class="header">
          <global-header />
        </el-header>
        <el-main class="main">
          <router-view />
        </el-main>
        <el-footer class="footer">
          <span>
            © 2025 <a href="https://ylfbx329.github.io/" target="_blank">叶子的博客</a>
          </span>
        </el-footer>
      </el-container>
    </div>
  </div>
</template>

<script lang="ts" setup>
import GlobalHeader from '@/components/GlobalHeader.vue'
</script>

<style scoped>
#basicLayout .header {
  height: 60px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 2000;
  padding: 0;
}

#basicLayout .main {
  padding-top: 60px;
  padding-bottom: 0;
}

#basicLayout .footer {
  height: 60px;
  display: flex;
  justify-content: center;
  align-items: center;
  background: #f5f5f5;
}
</style>
