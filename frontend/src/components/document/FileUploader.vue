<template>
  <el-upload
    drag
    :auto-upload="false"
    :show-file-list="true"
    :multiple="multiple"
    :accept="accept"
    :on-change="handleChange"
    :file-list="fileList"
    list-type="text"
  >
    <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
    <div class="el-upload__text">
      拖拽文件到此处，或 <em>点击选择文件</em>
    </div>
    <template #tip>
      <div class="el-upload__tip">
        支持 PDF / Word / Excel / TXT / Markdown / HTML 格式
      </div>
    </template>
  </el-upload>
  <div v-if="fileList.length > 0" style="margin-top: 16px; text-align: right">
    <el-button type="primary" :loading="uploading" @click="$emit('start-upload', fileList)">
      {{ uploading ? '上传中...' : '开始上传' }}
    </el-button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'

const props = defineProps({
  accept: { type: String, default: '.pdf,.docx,.xlsx,.txt,.md,.html' },
  multiple: { type: Boolean, default: false },
  uploading: { type: Boolean, default: false },
})

const emit = defineEmits(['start-upload', 'file-change'])
const fileList = ref([])

function handleChange(file, files) {
  fileList.value = files.map((f) => ({
    name: f.name,
    raw: f.raw,
    size: f.size,
  }))
  emit('file-change', fileList.value)
}
</script>
