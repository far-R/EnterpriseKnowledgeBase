<template>
  <div class="app-layout">
    <Sidebar />
    <div class="app-main">
      <Navbar :scrolled="scrolled" />
      <main class="app-content" ref="contentRef" @scroll="handleScroll">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Sidebar from './Sidebar.vue'
import Navbar from './Navbar.vue'

const contentRef = ref(null)
// 内容区滚动时顶栏才显示发丝底线（iOS 导航栏行为）
const scrolled = ref(false)

function handleScroll() {
  scrolled.value = (contentRef.value?.scrollTop || 0) > 4
}
</script>
