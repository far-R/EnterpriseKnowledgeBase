<template>
  <div class="app-layout">
    <Sidebar />
    <div class="app-main">
      <Navbar />
      <div class="app-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import Sidebar from './Sidebar.vue'
import Navbar from './Navbar.vue'
</script>
