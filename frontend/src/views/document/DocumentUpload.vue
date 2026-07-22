<template>
  <div class="page-container">
    <div class="page-header">
      <h2>上传文档</h2>
    </div>

    <el-form label-width="100px">
      <el-form-item label="分类目录">
        <CategorySelect v-model="form.category_id" :categories="categories" style="max-width: 400px" />
      </el-form-item>
      <el-form-item label="标签">
        <el-input v-model="form.tags" placeholder="多个标签用逗号分隔，如: 制度,人事,考勤" style="max-width: 400px" />
      </el-form-item>
    </el-form>

    <FileUploader
      :uploading="uploading"
      multiple
      @start-upload="handleUpload"
    />

    <el-alert v-if="uploadResult" :title="uploadResult" type="success" show-icon closable style="margin-top: 16px" />
    <el-alert v-if="uploadError" :title="uploadError" type="error" show-icon closable style="margin-top: 16px" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import FileUploader from '@/components/document/FileUploader.vue'
import CategorySelect from '@/components/document/CategorySelect.vue'
import { uploadDocument, getCategories } from '@/api/document'
import { ElMessage } from 'element-plus'

const uploading = ref(false)
const uploadResult = ref('')
const uploadError = ref('')
const categories = ref([])

const form = reactive({
  category_id: 'default',
  tags: '',
})

onMounted(async () => {
  try {
    categories.value = await getCategories()
  } catch {}
})

async function handleUpload(files) {
  uploading.value = true
  uploadResult.value = ''
  uploadError.value = ''

  let success = 0
  let failed = 0

  for (const file of files) {
    try {
      const formData = new FormData()
      formData.append('file', file.raw)
      formData.append('category_id', form.category_id)
      formData.append('tags', form.tags)
      await uploadDocument(formData)
      success++
    } catch (err) {
      failed++
      console.error(`上传失败: ${file.name}`, err)
    }
  }

  uploading.value = false

  if (success > 0) {
    uploadResult.value = `上传完成: ${success} 个文件成功${failed > 0 ? `, ${failed} 个失败` : ''}`
    ElMessage.success(uploadResult.value)
  }
  if (failed > 0 && success === 0) {
    uploadError.value = `上传失败: ${failed} 个文件上传失败，请检查文件格式`
    ElMessage.error(uploadError.value)
  }
}
</script>
