<script setup>
import {watch,onMounted } from 'vue';
import { useDriveStore } from '@/stores/auth';
import DrivesList from '@/components/drives-list.vue';
import { useRouter } from 'vue-router';
import { useAuthStore ,useCompanyStore } from '@/stores/auth';
import { toast } from 'vue3-toastify';


const authStore= useAuthStore();
const driveStore = useDriveStore();
const router= useRouter();
const companyStore=useCompanyStore();

async function setActive(driveId){
  authStore.startLoading();
  try{
  const response= await fetch('http://127.0.0.1:5000/company/drive/active',{
  method:'POST',
  headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
  body:JSON.stringify({ drive_id:driveId })
  });
  const data= await response.json()
  if (response.ok){
    const companyId = companyStore.companyDetails?.company?.id;
    await driveStore.loadDrivesByStatus('upcoming', companyId);
    toast.success(data.message)
    } else {
    toast.error(data.message)
    }}
    catch (error) {
    toast.error("Error setting drive as active");
  }
  authStore.stopLoading();
  }

watch(
  () => companyStore.companyDetails?.company?.id,
  (newId) => {
    if (newId) {
      console.log("ID exists, fetching drives:", newId)
      driveStore.loadDrivesByStatus('upcoming', newId)
    }
  },
  { immediate: true }
)
</script>

<template>
  <DrivesList :drives="driveStore.drives">
     <template #status>
      <th scope="col" class="py-3 text-muted">Approval Status</th>
     </template>
     <template #statusValue="{drive}">
      <td>
        <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{'bg-secondary': drive.approval_status === 'pending',
                      'bg-success': drive.approval_status === 'approved',
                      'bg-danger': drive.approval_status==='rejected'}">
                  {{ drive.approval_status }}
                </span>
      </td>
     </template>
    <template #actions="{drive}">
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
        @click="setActive(drive.id)"
        class="btn rounded-pill btn-outline-success"
      >
        Set as Active
      </button>
    </div>
    </template>
  </DrivesList>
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