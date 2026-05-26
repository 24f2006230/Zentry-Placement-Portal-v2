<script setup>
import { onMounted } from 'vue';
import { useDriveStore } from '@/stores/auth';
import DrivesList from '@/components/drives-list.vue';

const driveStore = useDriveStore();

onMounted(() => {
  driveStore.loadDrivesByStatus('active');
});
</script>

<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
<DrivesList :drives="driveStore.drives">
    <template #actions="{ drive }">
      <button
        type="button"
        @click="router.push(`/drive/${drive.drive_id}`)"
        class="btn btn-sm btn-outline-primary"
      >
        Info
      </button>
    </template>
    </DrivesList>
</div>
</template>