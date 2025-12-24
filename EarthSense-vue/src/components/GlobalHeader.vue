<template>
  <div id="globalHeader">
    <div class="title-bar">
      <img alt="logo" class="logo" src="../assets/logo.png" />
      <div class="title">EarthSense</div>
    </div>
    <div class="menu">
      <el-menu :default-active="$route.path" mode="horizontal" router>
        <el-menu-item index="/">首页</el-menu-item>
        <el-menu-item index="/images">数据概览</el-menu-item>
        <el-sub-menu index="c_task">
          <template #title>常规遥感任务</template>
          <el-menu-item index="/c_task/classify">遥感分类</el-menu-item>
          <el-menu-item index="/c_task/segment">遥感分割</el-menu-item>
          <el-menu-item index="/c_task/tgt_detect">目标检测</el-menu-item>
          <el-menu-item index="/c_task/chg_detect">变化检测</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="s_task">
          <template #title>特殊遥感任务</template>
          <el-menu-item index="/s_task/invert">遥感反演</el-menu-item>
          <el-menu-item index="/s_task/map">遥感制图</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </div>
    <div class="login">
      <el-button type="primary">登录</el-button>
    </div>
  </div>
</template>

<script lang="ts" setup></script>

<style scoped>
#globalHeader {
  display: flex;
  align-items: center;
  padding: 0 20px;
  background-color: var(--el-menu-bg-color);
  border-bottom: 1px solid var(--el-menu-border-color);
}

.title-bar {
  display: flex;
  align-items: center; /* 垂直居中 */
  width: 10%;
}

.logo {
  height: 48px;
}

.title {
  font-size: 18px;
  margin-left: 10px;
}

.menu {
  width: 80%;
}

.el-menu {
  border-bottom: 0;
}

.login {
  display: flex;
  justify-content: end; /* 水平居中 */
  align-items: center; /* 垂直居中 */
  width: 10%;
}
</style>
