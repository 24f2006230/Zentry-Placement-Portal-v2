<script setup>
import {watch, onMounted} from 'vue';

import { useDriveStore ,useCompanyStore } from '@/stores/store';
import DrivesList from '@/components/drives-list.vue';
import { useRouter } from 'vue-router';


const driveStore = useDriveStore();
const router=useRouter();
const companyStore=useCompanyStore();

onMounted(() => {
  const existingId = companyStore.companyDetails?.company?.id
  if (existingId) {
    driveStore.loadDrivesByStatus('closed', existingId)
  }
})
watch(
  () => companyStore.companyDetails?.company?.id,
  (newId) => {
    if (newId) {
      driveStore.loadDrivesByStatus('closed', newId);
    }
  }
)
</script>
<template>
<div class="w-100 m-0">
<DrivesList :drives="driveStore.drives">
    <template #actions="{ drive }">
      <div class="d-flex gap-2 m-0 flex-wrap">
      <button
        type="button"
        @click="router.push(`/company-dashboard/drive/${drive.id}`)"
        class="btn rounded-pill btn-primary"
      >
        Info
      </button>
      <button
        type="button"
        @click="router.push(`/company-dashboard/drive/${drive.id}/applications`)"
        class="btn rounded-pill btn-dark"
      >
        Applications
      </button>
      </div>
    </template>
    </DrivesList>
</div>
</template>