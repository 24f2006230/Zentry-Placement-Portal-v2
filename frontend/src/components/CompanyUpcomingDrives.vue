<script setup>
import { onMounted } from 'vue';
import { useDriveStore } from '@/stores/auth';
import DrivesList from '@/components/drives-list.vue';
import { useRouter } from 'vue-router';

const driveStore = useDriveStore();
const router= useRouter();

onMounted(() => {
  driveStore.loadDrivesByStatus('upcoming'); // Pull upcoming records
});
</script>

<template>
  <DrivesList :drives="driveStore.drives">
    <template #actions="{drive}">
        <button 
        type="button"
        @click="router.push(`/drive/${drive.drive_id}`)"
        class="btn btn-sm btn-outline-primary"
      >
        Info
      </button>
    </template>
  </DrivesList>
</template>