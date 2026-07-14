<script setup>
</script>

<template>
  <div class="home-wrapper">
    <section class="hero-section d-flex align-items-center pt-5">
      <div class="container mt-5">
        <div class="row align-items-center min-vh-75">
          <div class="col-lg-6 mb-5 mb-lg-0 text-center text-lg-start pe-lg-5">
            <span class="badge bg-dark text-uppercase px-3 py-2 rounded-pill mb-3 shadow-sm">
              Welcome to Zentry
            </span>
            <h1 class="display-4 fw-bolder mb-4 text-dark" style="letter-spacing: -1px;">
              Empowering Your <br />
              <span class="text-primary">Career Journey</span>
            </h1>
            <p class="lead text-secondary mb-5 pe-lg-4">
              The unified placement portal designed to seamlessly connect ambitious students with top-tier companies. Streamline your recruitment process from application to offer.
            </p>
            <div class="d-flex flex-column flex-sm-row gap-3 justify-content-center justify-content-lg-start">
              <RouterLink to="/register" class="btn btn-primary btn-lg px-5 py-3 fw-bold shadow-sm rounded-3">
                Register
              </RouterLink>
              <RouterLink to="/login" class="btn btn-outline-dark btn-lg px-5 py-3 fw-bold rounded-3">
                Login
              </RouterLink>
            </div>
          </div>
          <div class="col-lg-6 text-center ps-lg-5">
            <div class="hero-image-wrapper p-2 bg-white rounded-4 shadow-lg border">
               <div class="bg-light rounded-3 p-5" style="height: 400px; border: 2px dashed #dee2e6;">
                  <div class="d-flex h-100 align-items-center justify-content-center text-muted flex-column">
                    <img src="F:\Zentry_24f2006230\frontend\public\android-chrome-512x512.png" style="height: 250px;"></img>
                  </div>
               </div>
            </div>
          </div>
        </div>
      </div>
    </section>
    <section class="features-section py-5 mt-5 bg-white border-top">
      <div class="container py-5">
        <div class="text-center mb-5 pb-3">
          <h2 class="fw-bold display-6">Why Choose Zentry?</h2>
          <p class="text-secondary lead">Built to simplify and accelerate the campus placement drive.</p>
        </div>
        
        <div class="row g-4">
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm p-4 text-center hover-card transition-base">
              <div class="card-body">
                <div class="feature-icon bg-primary bg-opacity-10 text-primary mb-4 mx-auto rounded-circle d-flex align-items-center justify-content-center" style="width: 70px; height: 70px;">
                  <h3 class="m-0 fw-bold">1</h3>
                </div>
                <h5 class="card-title fw-bold mb-3">Streamlined Hiring</h5>
                <p class="card-text text-secondary">
                  Manage student applications, schedule multi-round interviews, and update statuses all from a single, centralized dashboard.
                </p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm p-4 text-center hover-card transition-base">
              <div class="card-body">
                <div class="feature-icon bg-dark bg-opacity-10 text-dark mb-4 mx-auto rounded-circle d-flex align-items-center justify-content-center" style="width: 70px; height: 70px;">
                  <h3 class="m-0 fw-bold">2</h3>
                </div>
                <h5 class="card-title fw-bold mb-3">Verified Profiles</h5>
                <p class="card-text text-secondary">
                  Access standardized, college-verified academic records and resumes, ensuring high-quality candidate matching for every role.
                </p>
              </div>
            </div>
          </div>

          <!-- Feature 3 -->
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm p-4 text-center hover-card transition-base">
              <div class="card-body">
                <div class="feature-icon bg-primary bg-opacity-10 text-primary mb-4 mx-auto rounded-circle d-flex align-items-center justify-content-center" style="width: 70px; height: 70px;">
                  <h3 class="m-0 fw-bold">3</h3>
                </div>
                <h5 class="card-title fw-bold mb-3">Real-time Analytics</h5>
                <p class="card-text text-secondary">
                  Generate instant reports on placement statistics, company turnout, and offer rollouts to track institutional success.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-wrapper {
  background-color: #f8f9fa;
  min-height: 100vh;
}

.hero-section {
  min-height: 85vh;
}
.transition-base {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.hover-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 1rem 3rem rgba(0,0,0,.1) !important;
}

.btn {
  letter-spacing: 0.5px;
}
</style>