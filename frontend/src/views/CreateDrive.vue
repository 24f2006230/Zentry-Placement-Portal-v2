<script setup>
import { useAuthStore } from '@/stores/auth';
import CreateDrive from '@/components/driveform.vue'
const authStore=useAuthStore();


</script>


<template>
<CreateDrive/>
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