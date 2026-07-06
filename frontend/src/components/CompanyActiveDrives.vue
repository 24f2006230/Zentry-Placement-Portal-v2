<script setup>
import {watch, onMounted} from 'vue';

import { useDriveStore ,useCompanyStore } from '@/stores/auth';
import DrivesList from '@/components/drives-list.vue';
import { useRouter } from 'vue-router';


const driveStore = useDriveStore();
const router=useRouter();
const companyStore=useCompanyStore();
const id=companyStore.companyDetails?.company?.id

onMounted(() => {
  const existingId = companyStore.companyDetails?.company?.id
  if (existingId) {
    console.log("ID already exists in store, fetching drives immediately:", existingId)
    driveStore.loadDrivesByStatus('active', existingId)
  }
})
watch(
  // We add .company.id to correctly dig into the nested object
  () => companyStore.companyDetails?.company?.id,
  (newId) => {
    if (newId) {
      console.log("Successfully found the ID:", newId);
      // Now this will fire with the correct ID!
      driveStore.loadDrivesByStatus('active', newId);
    }
  }
)
</script>

<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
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
        @click="router.push(`/company-dashboard/drive/${drive.id}/edit`)"
        class="btn rounded-pill btn-secondary"
      >
        Edit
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