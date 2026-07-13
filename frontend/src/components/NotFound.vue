<template>
  <div class="container d-flex flex-column align-items-center justify-content-center vh-100 text-center">
    <h1 class="display-1 fw-bold text-danger">404</h1>
    <h2 class="mb-4">Page Not Found</h2>
    <p class="lead mb-4">The route you are looking for does not exist or you don't have permission to view it.</p>
    <router-link to="/login" class="btn btn-primary">
      Return to Dashboard
    </router-link>
  </div>
</template>

<script>
export default {
  name: 'NotFound'
}
</script>