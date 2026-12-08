<template>
  <div id="layout">
    <el-container class="container">
      <el-header class="header">
        <Header/>
      </el-header>
      <el-container class="content">
        <el-aside class="aside">
          <LeftAside/>
        </el-aside>
        <el-main class="main">
          <Map/>
        </el-main>
        <el-aside class="aside">
          <RightAside/>
        </el-aside>
      </el-container>
      <el-footer class="footer">
        <Footer/>
      </el-footer>
    </el-container>
  </div>
</template>

<script lang="ts" setup>
import Header from "@/layout/Header.vue";
import LeftAside from "@/layout/LeftAside.vue";
import Map from "@/components/Map.vue";
import RightAside from "@/layout/RightAside.vue";
import Footer from "@/layout/Footer.vue";
</script>

<style scoped>
.container {
  height: 100vh;
}

.header {
  height: 56px;
  background: #172B40;
}

.aside {
  width: 500px;
  padding: 20px;
  background: #F1F5F9;
}

.main {
  padding: 0;
}

.footer {
  height: 28px;
  background: #E2E8F0;
}
</style>
