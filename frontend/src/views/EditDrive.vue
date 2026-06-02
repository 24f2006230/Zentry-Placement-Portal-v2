<script setup>
import EditDrive from '@/components/driveform.vue'
</script>
<template>
    <div class="container-fluid">
    <EditDrive/>
    </div>
</template>
<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>