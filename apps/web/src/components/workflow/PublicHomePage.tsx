"use client";

import React, { useEffect, useRef, useState } from "react";

import * as THREE from "three";
import { Chart } from "chart.js/auto";

export function PublicHomePage() {
  const rootRef = useRef<HTMLDivElement>(null);
  
  // React States for mock dashboard interactions
  const [products, setProducts] = useState([
    { id: 1, name: "Wireless Keyboard", quantity: 150, price: 49.99, value: 7498.50, alert: "In Stock", isNew: false },
    { id: 2, name: "Mechanical Mouse", quantity: 12, price: 79.99, value: 959.88, alert: "Low Stock", isNew: false },
    { id: 3, name: "USB-C Hub Multiport", quantity: 85, price: 29.99, value: 2549.15, alert: "In Stock", isNew: false }
  ]);

  const [customers, setCustomers] = useState([
    { id: 1, name: "Alice Smith", company: "Aero Design", value: "€12,500", status: "Active" },
    { id: 2, name: "Bob Johnson", company: "ByteCorp Labs", value: "€4,200", status: "Proposal" }
  ]);

  // Modal displays
  const [showProductModal, setShowProductModal] = useState(false);
  const [showCustomerModal, setShowCustomerModal] = useState(false);

  // Form states
  const [newProdName, setNewProdName] = useState("");
  const [newProdQty, setNewProdQty] = useState("");
  const [newProdPrice, setNewProdPrice] = useState("");

  const [newCustName, setNewCustName] = useState("");
  const [newCustCompany, setNewCustCompany] = useState("");
  const [newCustValue, setNewCustValue] = useState("");

  // AI Brain Prompt Simulation
  const [aiPrompt, setAiPrompt] = useState("");
  const [aiResponse, setAiResponse] = useState("Ask a question above to consult the AI Business Brain...");
  const [isTyping, setIsTyping] = useState(false);

  // Refs
  const chart1Ref = useRef<Chart | null>(null);
  const chart2Ref = useRef<Chart | null>(null);
  const aiTypingIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const productHighlightTimeoutsRef = useRef<Set<ReturnType<typeof setTimeout>>>(new Set());
  
  // Three.js refs
  const threeRendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const threeAnimationIdRef = useRef<number | null>(null);
  const threeCleanupHandlers = useRef<any>(null);

  // Tools for scrolling partner logos marquee
  const tools = [
    { name: "Codex", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M16 18l6-6-6-6M8 6L2 12l6 6M13 5l-2 14"/></svg> },
    { name: "VS Code", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 3L2 12.5l7.5 3.5 3 6L22 3z"/></svg> },
    { name: "Claude Code", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2L2 22h20L12 2z"/></svg> },
    { name: "ChatGPT", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M4 12h4M16 12h4"/></svg> },
    { name: "Cursor", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M3 3l7.07 16.97 2.51-5.66 5.66-2.51L3 3z"/></svg> },
    { name: "Windsurf", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M2 12h20M2 8h20M2 16h20"/></svg> },
    { name: "Supabase", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg> },
    { name: "Postman", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5zm0 10L2 17l10 5 10-5-10-5z"/></svg> },
    { name: "Next.js", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M8 16V8l8 8V8"/></svg> },
    { name: "React", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(30 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(90 12 12)"/><circle cx="12" cy="12" r="2"/></svg> },
    { name: "Grep", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.3-4.3"/></svg> },
    { name: "TypeScript", icon: <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 8h6M10 8v8"/></svg> }
  ];

  // Add Product form handler
  const handleAddProduct = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newProdName || !newProdQty || !newProdPrice) return;
    
    const qty = parseInt(newProdQty) || 0;
    const price = parseFloat(newProdPrice) || 0;
    const value = qty * price;
    const alertText = qty <= 15 ? "Low Stock" : "In Stock";

    const newProd = {
      id: Date.now(),
      name: newProdName,
      quantity: qty,
      price: price,
      value: value,
      alert: alertText,
      isNew: true
    };

    setProducts(prev => [newProd, ...prev]);
    
    // Reset form
    setNewProdName("");
    setNewProdQty("");
    setNewProdPrice("");
    setShowProductModal(false);

    // Fade out row flash highlight
    const highlightTimeout = setTimeout(() => {
      setProducts(prev => prev.map(p => p.id === newProd.id ? { ...p, isNew: false } : p));
      productHighlightTimeoutsRef.current.delete(highlightTimeout);
    }, 2000);
    productHighlightTimeoutsRef.current.add(highlightTimeout);
  };

  // Add Customer form handler
  const handleAddCustomer = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCustName || !newCustCompany || !newCustValue) return;

    const newCust = {
      id: Date.now(),
      name: newCustName,
      company: newCustCompany,
      value: newCustValue.startsWith("€") ? newCustValue : "€" + newCustValue,
      status: "Active"
    };

    setCustomers(prev => [newCust, ...prev]);

    // Reset form
    setNewCustName("");
    setNewCustCompany("");
    setNewCustValue("");
    setShowCustomerModal(false);
  };

  // Trigger typewriter effect
  const triggerAiQuery = (queryText: string) => {
    if (isTyping) return;
    setAiPrompt(queryText);
    setIsTyping(true);
    setAiResponse("Scanning database...");

    let responseText = "";
    if (queryText.toLowerCase().includes("stock")) {
      responseText = "AI Brain Analysis: Mechanical Mouse is currently LOW ON STOCK (12 units remaining). Recommended actions: re-order 50 units from manufacturer.";
    } else if (queryText.toLowerCase().includes("documents") || queryText.toLowerCase().includes("docs")) {
      responseText = "AI Brain Analysis: 3 new invoices and 1 contract uploaded today. Search vectors indexed successfully.";
    } else if (queryText.toLowerCase().includes("customers") || queryText.toLowerCase().includes("client")) {
      responseText = "AI Brain Analysis: Active CRM pipeline values €16,700. Client satisfaction rate is at 98.4%.";
    } else {
      responseText = `AI Brain Analysis: Workspace processes operational. No anomalies found. Query topic: "${queryText}".`;
    }

    let index = 0;
    setAiResponse("");
    
    if (aiTypingIntervalRef.current) {
      clearInterval(aiTypingIntervalRef.current);
    }

    const interval = setInterval(() => {
      if (index < responseText.length) {
        const nextCharacter = responseText.charAt(index);
        index++;
        setAiResponse(prev => prev + nextCharacter);
      } else {
        clearInterval(interval);
        aiTypingIntervalRef.current = null;
        setIsTyping(false);
      }
    }, 25);
    aiTypingIntervalRef.current = interval;
  };

  useEffect(() => {
    const root = rootRef.current;
    if (!root) return;
    const originalBodyOverflow = document.body.style.overflow;
    const highlightTimeouts = productHighlightTimeoutsRef.current;

    // --- 0. Loading Experience Overlay ---
    const loader = root.querySelector('#loader-overlay') as HTMLElement;
    const getStartedBtns = root.querySelectorAll(
      '.btn-get-started, .btn-dashboard-cta, .btn-cta-start, .btn-signup, .btn-pricing-action'
    );
    const loaderText1 = root.querySelector('#loader-text-1') as HTMLElement;
    const loaderText2 = root.querySelector('#loader-text-2') as HTMLElement;
    const loaderText3 = root.querySelector('#loader-text-3') as HTMLElement;

    const loadersTimeouts: any[] = [];

    const handleGetStartedClick = (e: Event) => {
      e.preventDefault();
      if (!loader || !loaderText1 || !loaderText2 || !loaderText3) {
        window.location.href = '/signup';
        return;
      }
      
      loader.classList.remove('hidden');
      document.body.style.overflow = 'hidden';
      
      loaderText1.classList.remove('hidden');
      loaderText2.classList.add('hidden');
      loaderText3.classList.add('hidden');

      const t1 = setTimeout(() => {
        loaderText1.classList.add('hidden');
        loaderText2.classList.remove('hidden');
      }, 800);

      const t2 = setTimeout(() => {
        loaderText2.classList.add('hidden');
        loaderText3.classList.remove('hidden');
      }, 1600);

      const t3 = setTimeout(() => {
        loader.classList.add('hidden');
        document.body.style.overflow = '';
        window.location.href = '/signup';
      }, 2600);

      loadersTimeouts.push(t1, t2, t3);
    };

    getStartedBtns.forEach(btn => {
      btn.addEventListener('click', handleGetStartedClick);
    });

    // --- 1. IntersectionObserver for Scroll Reveal ---
    const scrollElements = root.querySelectorAll('.scroll-reveal');
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
        }
      });
    }, {
      threshold: 0.1,
      rootMargin: "0px 0px -10% 0px"
    });

    scrollElements.forEach((el) => {
      observer.observe(el);
    });

    // --- 2. Mobile Navigation Toggle ---
    const mobileToggle = root.querySelector('#mobile-menu-toggle') as HTMLButtonElement;
    const navMenu = root.querySelector('.nav-menu') as HTMLElement;

    const handleMobileToggle = () => {
      if (!mobileToggle || !navMenu) return;
      navMenu.classList.toggle('active');
      mobileToggle.classList.toggle('active');
      
      const spans = mobileToggle.querySelectorAll('span');
      if (spans.length === 3) {
        if (mobileToggle.classList.contains('active')) {
          spans[0].style.transform = 'rotate(45deg) translate(6px, 6px)';
          spans[1].style.opacity = '0';
          spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
        } else {
          spans[0].style.transform = 'none';
          spans[1].style.opacity = '1';
          spans[2].style.transform = 'none';
        }
      }
    };

    if (mobileToggle) {
      mobileToggle.addEventListener('click', handleMobileToggle);
    }

    // --- 3. Chart.js Configurations ---
    const ctxPortfolio = root.querySelector('#portfolioChart') as HTMLCanvasElement;
    if (ctxPortfolio) {
      const gradient = ctxPortfolio.getContext('2d')?.createLinearGradient(0, 0, 0, 200);
      if (gradient) {
        gradient.addColorStop(0, 'rgba(30, 80, 255, 0.45)');
        gradient.addColorStop(1, 'rgba(30, 80, 255, 0.0)');
      }
       chart1Ref.current = new Chart(ctxPortfolio, {
        type: 'line',
        data: {
          labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
          datasets: [{
            label: 'Workspace Transactions',
            data: [420, 510, 480, 690, 710, 820, 950, 980, 1150, 1090, 1280, 1420],
            borderColor: '#1e50ff',
            borderWidth: 3,
            fill: true,
            backgroundColor: gradient,
            tension: 0.4,
            pointRadius: 0,
            pointHoverRadius: 6,
            pointHoverBackgroundColor: '#ffffff',
            pointHoverBorderColor: '#1e50ff',
            pointHoverBorderWidth: 3,
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: false
            },
            tooltip: {
              mode: 'index',
              intersect: false,
              backgroundColor: '#0d1118',
              titleColor: '#94a3b8',
              bodyColor: '#ffffff',
              borderColor: 'rgba(255,255,255,0.08)',
              borderWidth: 1,
              padding: 10,
              displayColors: false,
              callbacks: {
                label: function(context: any) {
                  return 'Workflows: ' + context.parsed.y.toLocaleString();
                }
              }
            }
          },
          scales: {
            x: {
              grid: {
                display: false
              },
              ticks: {
                color: '#64748b',
                font: {
                  family: 'Outfit',
                  size: 11
                }
              }
            },
            y: {
              grid: {
                color: 'rgba(255, 255, 255, 0.03)'
              },
              ticks: {
                color: '#64748b',
                font: {
                  family: 'Outfit',
                  size: 11
                },
                callback: function(value: any) {
                  return value.toLocaleString();
                }
              }
            }
          }
        }
      });
    }

    const ctxRepartition = root.querySelector('#repartitionChart') as HTMLCanvasElement;
    const legendContainer = root.querySelector('#repartition-legend');
    const assetData = [
      { name: 'Products', symbol: 'PROD', value: 56, percent: 56, color: '#1e50ff' },
      { name: 'Customers', symbol: 'CUST', value: 29, percent: 29, color: '#8b5cf6' },
      { name: 'Documents', symbol: 'DOCS', value: 15, percent: 15, color: '#06b6d4' }
    ];

    if (ctxRepartition) {
      chart2Ref.current = new Chart(ctxRepartition, {
        type: 'doughnut',
        data: {
          labels: assetData.map(a => a.name),
          datasets: [{
            data: assetData.map(a => a.value),
            backgroundColor: assetData.map(a => a.color),
            borderWidth: 0,
            hoverOffset: 4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '75%',
          plugins: {
            legend: {
              display: false
            },
            tooltip: {
              backgroundColor: '#0d1118',
              titleColor: '#94a3b8',
              bodyColor: '#ffffff',
              borderColor: 'rgba(255,255,255,0.08)',
              borderWidth: 1,
              padding: 10,
              callbacks: {
                label: function(context: any) {
                  const val = context.raw;
                  return ' ' + val + '%';
                }
              }
            }
          }
        }
      });

      if (legendContainer) {
        legendContainer.innerHTML = '';
        assetData.forEach(asset => {
          const item = document.createElement('div');
          item.className = 'legend-item';
          item.innerHTML = `
            <span class="legend-color" style="background-color: ${asset.color}"></span>
            <span class="legend-text" style="color: #94a3b8">${asset.name} (${asset.percent}%)</span>
          `;
          legendContainer.appendChild(item);
        });
      }
    }

    // --- 4. Three.js Background Vortex Scene ---
    const canvas = root.querySelector('#bg-canvas') as HTMLCanvasElement;
    if (canvas) {
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
      camera.position.z = 10;

      const renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.25));
      renderer.setSize(window.innerWidth, window.innerHeight);
      threeRendererRef.current = renderer;

      const mesh = new THREE.Group();
      scene.add(mesh);

      const count = 35; // 35 primary geometric molecules
      const specCount = 15; // 15 tiny glowing white sparks
      const molecules: any[] = [];

      const material = new THREE.MeshStandardMaterial({
        color: 0xcc0024, // Bright high-gloss crimson
        roughness: 0.12,
        metalness: 0.85,
        side: THREE.DoubleSide
      });

      const specMaterial = new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        opacity: 0.95
      });

      const geometries = [
        new THREE.IcosahedronGeometry(1, 0),
        new THREE.OctahedronGeometry(1, 0),
        new THREE.TetrahedronGeometry(1, 0)
      ];
      const clonedGeometries: THREE.BufferGeometry[] = [];

      const specGeometry = new THREE.SphereGeometry(0.06, 6, 6);

      // Add primary geometric molecules
      for (let i = 0; i < count; i++) {
        const geom = geometries[Math.floor(Math.random() * geometries.length)].clone();
        clonedGeometries.push(geom);
        const scale = 0.3 + Math.random() * 0.85;
        geom.scale(scale, scale, scale);

        const m = new THREE.Mesh(geom, material);
        const radius = 1.5 + Math.random() * 9.5;
        const theta = Math.random() * Math.PI * 2;
        const z = -22 + Math.random() * 30; // Ranges through foreground and background

        m.position.set(Math.cos(theta) * radius, Math.sin(theta) * radius, z);

        molecules.push({
          mesh: m,
          radius: radius,
          theta: theta,
          z: z,
          speed: 0.0006 + Math.random() * 0.0024,
          rotSpeedX: 0.005 + Math.random() * 0.022,
          rotSpeedY: 0.005 + Math.random() * 0.022,
          rotSpeedZ: 0.005 + Math.random() * 0.022,
          zSpeed: -0.012 + Math.random() * 0.024,
          wobbleSpeed: 0.2 + Math.random() * 0.8,
          wobbleAmt: 0.1 + Math.random() * 0.25,
          phase: Math.random() * 100,
          isSpark: false
        });

        mesh.add(m);
      }

      // Add tiny glowing white sparks
      for (let i = 0; i < specCount; i++) {
        const m = new THREE.Mesh(specGeometry, specMaterial);
        const radius = 1.0 + Math.random() * 8.0;
        const theta = Math.random() * Math.PI * 2;
        const z = -22 + Math.random() * 30;

        m.position.set(Math.cos(theta) * radius, Math.sin(theta) * radius, z);

        molecules.push({
          mesh: m,
          radius: radius,
          theta: theta,
          z: z,
          speed: 0.0015 + Math.random() * 0.0035,
          rotSpeedX: 0,
          rotSpeedY: 0,
          rotSpeedZ: 0,
          zSpeed: -0.018 + Math.random() * 0.036,
          wobbleSpeed: 0.4 + Math.random() * 0.8,
          wobbleAmt: 0.05 + Math.random() * 0.15,
          phase: Math.random() * 100,
          isSpark: true
        });

        mesh.add(m);
      }

      const updateMeshPosition = () => {
        if (window.innerWidth < 768) {
          mesh.position.set(0, 0, -3);
          mesh.scale.set(0.9, 0.9, 0.9);
        } else if (window.innerWidth < 1024) {
          mesh.position.set(0, 0, -2);
          mesh.scale.set(1.1, 1.1, 1.1);
        } else {
          mesh.position.set(0, 0, -1);
          mesh.scale.set(1.3, 1.3, 1.3);
        }
      };
      updateMeshPosition();

      const ambientLight = new THREE.AmbientLight(0x2d0006, 1.2);
      scene.add(ambientLight);

      const spotLight = new THREE.DirectionalLight(0xffffff, 6.0);
      spotLight.position.set(-15, 12, 10);
      scene.add(spotLight);

      const roseLight = new THREE.DirectionalLight(0xff1a40, 3.5);
      roseLight.position.set(15, -6, -5);
      scene.add(roseLight);

      const rimLight = new THREE.DirectionalLight(0xffffff, 1.5);
      rimLight.position.set(0, -10, -8);
      scene.add(rimLight);

      const mouseLight = new THREE.PointLight(0xffffff, 5.0, 20);
      mouseLight.position.set(0, 0, 8);
      scene.add(mouseLight);

      let scrollY = 0;
      let currentScrollY = 0;
      if (typeof window !== 'undefined') {
        scrollY = window.scrollY || window.pageYOffset || document.documentElement.scrollTop || 0;
        currentScrollY = scrollY;
      }
      let mouseX = 0;
      let mouseY = 0;
      let targetRotationX = 0;
      let targetRotationY = 0;

      const handleScroll = () => {
        scrollY = window.scrollY || window.pageYOffset || document.documentElement.scrollTop || 0;
      };

      const handleMouseMove = (e: MouseEvent) => {
        mouseX = (e.clientX / window.innerWidth) - 0.5;
        mouseY = (e.clientY / window.innerHeight) - 0.5;
      };

      const handleResize = () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
        updateMeshPosition();
      };

      window.addEventListener('scroll', handleScroll, { passive: true });
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('resize', handleResize);

      const animate = () => {
        const frameId = requestAnimationFrame(animate);
        threeAnimationIdRef.current = frameId;

        // Smoothly interpolate scroll position to prevent scroll lag
        currentScrollY += (scrollY - currentScrollY) * 0.08;

        const scrollRotationY = currentScrollY * 0.0012;
        const scrollRotationX = currentScrollY * 0.0004;

        targetRotationY = scrollRotationY + (mouseX * 0.45);
        targetRotationX = scrollRotationX + (mouseY * 0.45);

        mesh.rotation.y += (targetRotationY - mesh.rotation.y) * 0.06;
        mesh.rotation.x += (targetRotationX - mesh.rotation.x) * 0.06;

        molecules.forEach(mol => {
          if (!mol.isSpark) {
            mol.mesh.rotation.x += mol.rotSpeedX;
            mol.mesh.rotation.y += mol.rotSpeedY;
            mol.mesh.rotation.z += mol.rotSpeedZ;
          }

          mol.theta += mol.speed;
          
          // Constantly move particle along Z
          mol.z += mol.zSpeed;
          if (mol.z < -22) mol.z = 8;
          if (mol.z > 8) mol.z = -22;
          
          // Combine constants vortex speed with user's scroll-driven position travel
          const scrollZOffset = currentScrollY * 0.012;
          const minZ = -22;
          const maxZ = 8;
          const range = maxZ - minZ;
          
          let finalZ = mol.z + scrollZOffset;
          let wrappedZ = ((finalZ - minZ) % range);
          if (wrappedZ < 0) wrappedZ += range;
          wrappedZ += minZ;
          
          const currentRadius = mol.radius + Math.sin(currentScrollY * 0.001 + mol.phase) * mol.wobbleAmt;
          mol.mesh.position.x = Math.cos(mol.theta) * currentRadius;
          mol.mesh.position.y = Math.sin(mol.theta) * currentRadius;
          mol.mesh.position.z = wrappedZ;
        });

        mouseLight.position.x += (mouseX * 15 - mouseLight.position.x) * 0.08;
        mouseLight.position.y += (-mouseY * 15 - mouseLight.position.y) * 0.08;

        renderer.render(scene, camera);
      };

      animate();

      threeCleanupHandlers.current = {
        scroll: handleScroll,
        mouse: handleMouseMove,
        resize: handleResize,
        geometries: geometries,
        clonedGeometries: clonedGeometries,
        specGeometry: specGeometry,
        material: material,
        specMaterial: specMaterial
      };
    }

    // --- 5. Smooth Scrolling for anchors ---
    const anchors = root.querySelectorAll('a[href^="#"]');
    const handleAnchorClick = function(this: HTMLAnchorElement, e: Event) {
      e.preventDefault();
      const targetId = this.getAttribute('href')?.substring(1);
      if (!targetId) return;
      const targetSection = root.querySelector(`#${targetId}`) as HTMLElement;
      if (targetSection) {
        const headerOffset = 80;
        const elementPosition = targetSection.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

        window.scrollTo({
          top: offsetPosition,
          behavior: 'smooth'
        });

        if (navMenu && navMenu.classList.contains('active')) {
          navMenu.classList.remove('active');
          mobileToggle?.classList.remove('active');
          const spans = mobileToggle?.querySelectorAll('span');
          if (spans && spans.length === 3) {
            spans[0].style.transform = 'none';
            spans[1].style.opacity = '1';
            spans[2].style.transform = 'none';
          }
        }
      }
    };

    anchors.forEach(anchor => {
      anchor.addEventListener('click', handleAnchorClick as any);
    });

    return () => {
      observer.disconnect();
      if (mobileToggle) {
        mobileToggle.removeEventListener('click', handleMobileToggle);
      }
      
      getStartedBtns.forEach(btn => {
        btn.removeEventListener('click', handleGetStartedClick);
      });

      if (chart1Ref.current) chart1Ref.current.destroy();
      if (chart2Ref.current) chart2Ref.current.destroy();
      loadersTimeouts.forEach(clearTimeout);
      if (aiTypingIntervalRef.current) {
        clearInterval(aiTypingIntervalRef.current);
        aiTypingIntervalRef.current = null;
      }
      highlightTimeouts.forEach(clearTimeout);
      highlightTimeouts.clear();
      document.body.style.overflow = originalBodyOverflow;

      if (threeAnimationIdRef.current) {
        cancelAnimationFrame(threeAnimationIdRef.current);
      }
      
      const handlers = threeCleanupHandlers.current;
      if (handlers) {
        window.removeEventListener('scroll', handlers.scroll);
        window.removeEventListener('mousemove', handlers.mouse);
        window.removeEventListener('resize', handlers.resize);
        handlers.clonedGeometries.forEach((g: any) => g.dispose());
        handlers.geometries.forEach((g: any) => g.dispose());
        handlers.specGeometry.dispose();
        handlers.material.dispose();
        handlers.specMaterial.dispose();
      }
      
      if (threeRendererRef.current) {
        threeRendererRef.current.dispose();
      }

      anchors.forEach(anchor => {
        anchor.removeEventListener('click', handleAnchorClick as any);
      });
    };
  }, []);

  return (
    <div className="black-wings-public-landing" ref={rootRef}>
      <canvas id="bg-canvas"></canvas>
      <div className="bg-gradient-backdrop"></div>

      {/* Loading Overlay */}
      <div id="loader-overlay" className="loader-overlay hidden">
        <div className="loader-content">
          <div className="loader-logo">
            <svg className="loader-logo-icon" viewBox="-120 -120 240 240" width="64" height="64" style={{marginRight: '16px'}}>
              <defs>
                <linearGradient id="loaderWingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#60a5fa" />
                  <stop offset="100%" stopColor="#3b82f6" />
                </linearGradient>
              </defs>
              <g fill="url(#loaderWingGrad)">
                <g id="loader-left-wing">
                  <path d="M -14,18 C -26,16 -34,10 -46,20 C -39,22 -31,24 -24,26 C -17,27 -15,24 -14,18 Z" />
                  <path d="M -20,4 C -34,2 -46,-4 -60,0 C -53,4 -46,8 -38,12 C -29,15 -23,12 -20,4 Z" />
                  <path d="M -24,-10 C -42,-14 -58,-22 -72,-20 C -66,-15 -58,-10 -50,-6 C -39,-2 -30,-4 -24,-10 Z" />
                  <path d="M -26,-22 C -46,-28 -66,-38 -82,-40 C -76,-33 -66,-26 -56,-20 C -44,-14 -32,-16 -26,-22 Z" />
                  <path d="M -26,-32 C -48,-40 -70,-52 -90,-60 C -85,-52 -74,-42 -63,-35 C -50,-28 -34,-28 -26,-32 Z" />
                  <path d="M -25,-42 C -50,-52 -75,-68 -95,-80 C -90,-72 -80,-60 -68,-52 C -54,-44 -36,-39 -25,-42 Z" />
                  <path d="M -20,-50 C -45,-62 -70,-80 -95,-100 C -93,-90 -83,-75 -70,-65 C -55,-55 -35,-48 -20,-50 Z" />
                </g>
                <use href="#loader-left-wing" transform="scale(-1, 1)" />
              </g>
            </svg>
            <span className="logo-text">Black Wings</span>
          </div>
          <div className="spinner"></div>
          <div className="loader-status">
            <p id="loader-text-1" className="loader-text">Loading Experience...</p>
            <p id="loader-text-2" className="loader-text hidden">Adding Animations...</p>
            <p id="loader-text-3" className="loader-text hidden">Adding Effects...</p>
          </div>
        </div>
      </div>

      {/* Header Sticky Navbar */}
      <header className="header">
        <div className="header-container">
          <a href="#" className="logo" id="header-logo">
            <svg className="logo-icon" viewBox="-120 -120 240 240" width="32" height="32" style={{marginRight: '10px'}}>
              <defs>
                <linearGradient id="headerWingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#60a5fa" />
                  <stop offset="100%" stopColor="#3b82f6" />
                </linearGradient>
              </defs>
              <g fill="url(#headerWingGrad)">
                <use href="#loader-left-wing" />
                <use href="#loader-left-wing" transform="scale(-1, 1)" />
              </g>
            </svg>
            <span>Black Wings</span>
          </a>
          
          <nav className="nav-menu">
            <a href="#solutions" className="nav-link">Solutions</a>
            <a href="#features" className="nav-link">Features</a>
            <a href="#services" className="nav-link">Services</a>
            <a href="#pricing" className="nav-link">Pricing</a>
          </nav>
          
          <div style={{display: 'flex', gap: '1rem', alignItems: 'center'}}>
            <a href="/login" className="nav-link" style={{fontSize: '0.95rem', fontWeight: '600'}}>Login</a>
            <button className="btn btn-primary btn-get-started" id="nav-get-started">
              Get Started
              <svg className="btn-arrow" viewBox="0 0 24 24" width="16" height="16">
                <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
          
          <button className="mobile-toggle" aria-label="Toggle menu" id="mobile-menu-toggle">
            <span></span>
            <span></span>
            <span></span>
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-bg-blur"></div>
        <div className="container hero-container">
          <h1 className="hero-title animate-fade-in">
            The future of <br />
            <span className="gradient-text">Black Wings.</span> <br />
            <span className="sub-hero-text">Business OS of Tomorrow.</span>
          </h1>
          
          <div className="hero-buttons animate-fade-in-delayed">
            <button className="btn btn-white btn-signup">
              Sign Up 
              <span className="circle-arrow-wrapper">
                <svg viewBox="0 0 24 24" width="12" height="12">
                  <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              </span>
            </button>
            <a href="#solutions" className="btn btn-outline" style={{textDecoration: 'none'}}>Discover More</a>
          </div>
        </div>
      </section>

      {/* Interactive Solutions Section */}
      <section id="solutions" className="solutions-section scroll-reveal">
        <div className="container">
          <div className="section-header">
            <div className="header-left">
              <span className="badge">SOLUTIONS</span>
              <h2 className="section-title">Revolutionize your <br />business workflows.</h2>
            </div>
            <div className="header-right">
              <p className="section-desc">
                Our AI solutions automate complex workspace tasks, monitor stock thresholds, index document search vectors, and drive customer CRM efficiency.
              </p>
              <div className="header-actions">
                <button className="btn btn-primary btn-dashboard-cta">
                  Get Started
                  <svg viewBox="0 0 24 24" width="16" height="16">
                    <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                </button>
                <a href="#features" className="btn btn-outline" style={{textDecoration: 'none'}}>View Features</a>
              </div>
            </div>
          </div>

          {/* Simulated Workspace Dashboard */}
          <div className="dashboard-mockup">
            <aside className="dashboard-sidebar">
              <div className="sidebar-brand">
                <svg className="logo-icon" viewBox="0 0 24 24" width="20" height="20">
                  <circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" strokeWidth="2"/>
                  <path d="M12 6v12M8 10h8" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                </svg>
                <span>Black Wings</span>
              </div>
              
              <nav className="sidebar-nav">
                <a href="#" className="sidebar-link active" onClick={e => e.preventDefault()}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16">
                    <rect x="3" y="3" width="7" height="9" rx="1" fill="none" stroke="currentColor" strokeWidth="2"/>
                    <rect x="14" y="3" width="7" height="5" rx="1" fill="none" stroke="currentColor" strokeWidth="2"/>
                    <rect x="3" y="16" width="7" height="5" rx="1" fill="none" stroke="currentColor" strokeWidth="2"/>
                    <rect x="14" y="12" width="7" height="9" rx="1" fill="none" stroke="currentColor" strokeWidth="2"/>
                  </svg>
                  <span>Dashboard</span>
                </a>
                
                <a href="#" className="sidebar-link" onClick={e => { e.preventDefault(); setShowCustomerModal(true); }}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2" />
                    <circle cx="9" cy="7" r="4" />
                  </svg>
                  <span>Customers</span>
                </a>
                
                <a href="#" className="sidebar-link" onClick={e => { e.preventDefault(); setShowProductModal(true); }}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M20 7l-8-4-8 4 8 4 8-4zM4 12l8 4 8-4M4 17l8 4 8-4"/>
                  </svg>
                  <span>Products / Stock</span>
                  <span className="badge-new">New</span>
                </a>
                
                <a href="#" className="sidebar-link" onClick={e => e.preventDefault()}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                    <path d="M14 2v6h6M16 13H8M16 17H8M10 9H8" />
                  </svg>
                  <span>Documents</span>
                </a>

                <a href="#" className="sidebar-link" onClick={e => e.preventDefault()}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z" />
                  </svg>
                  <span>Staff</span>
                </a>
                
                <a href="#" className="sidebar-link" onClick={e => e.preventDefault()}>
                  <svg className="sidebar-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="12" cy="12" r="3" />
                    <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 11-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 11-2.83-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 112.83 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" />
                  </svg>
                  <span>Settings</span>
                </a>
              </nav>
              
              <div className="sidebar-card">
                <div className="sidebar-card-icon">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                    <path d="M7 11V7a5 5 0 0110 0v4"/>
                  </svg>
                </div>
                <h4>Unlock AI Brain</h4>
                <p>Access advanced workspace tools.</p>
                <button className="btn btn-sidebar-upgrade btn-signup">Upgrade</button>
              </div>
            </aside>

            <main className="dashboard-main">
              <div className="dashboard-topbar">
                <div className="topbar-left">
                  <span className="breadcrumb">Workspace / Dashboard</span>
                  <h3 className="dashboard-title">Control Center</h3>
                </div>
                
                <div className="topbar-right">
                  <div className="user-profile">
                    <img src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=100&q=80" alt="Profile" />
                  </div>
                </div>
              </div>
              
              <div className="dashboard-balance-row">
                <div className="balance-info">
                  <span className="balance-label">Workspace Health</span>
                  <div className="balance-value-container">
                    <h2 className="balance-value" id="dashboard-balance" style={{color: '#10b981'}}>Operational</h2>
                    <span className="balance-trend green" style={{marginLeft: '15px'}}>100% Stable</span>
                  </div>
                </div>
                <div className="timeframe-selector">
                  <button className="time-btn">1D</button>
                  <button className="time-btn">7D</button>
                  <button className="time-btn active">1M</button>
                  <button className="time-btn">1Y</button>
                </div>
              </div>
              
              <div className="dashboard-grid">
                {/* Analytics */}
                <div className="dashboard-card chart-card">
                  <div className="card-header">
                    <h4>Workspace Analytics</h4>
                    <span className="dot-indicator">Live</span>
                  </div>
                  <div className="chart-container">
                    <canvas id="portfolioChart"></canvas>
                  </div>
                </div>
                
                {/* Ask AI Business Brain widget */}
                <div className="dashboard-card swap-card">
                  <div className="card-header">
                    <h4>Ask AI Business Brain</h4>
                  </div>
                  
                  <div className="swap-inputs" style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
                    <div className="swap-input-group" style={{padding: '0.8rem 1rem'}}>
                      <div className="swap-input-header">
                        <label>AI Prompt Console</label>
                      </div>
                      <div className="swap-input-control" style={{display: 'flex', gap: '0.5rem'}}>
                        <input 
                          type="text" 
                          placeholder="Ask AI Brain..." 
                          value={aiPrompt}
                          onChange={e => setAiPrompt(e.target.value)}
                          onKeyDown={e => { if (e.key === 'Enter') triggerAiQuery(aiPrompt); }}
                          style={{width: '100%', fontSize: '0.9rem', color: '#ffffff'}} 
                        />
                      </div>
                    </div>
                    
                    <div style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '10px', padding: '1rem', minHeight: '100px', maxHeight: '120px', overflowY: 'auto', fontSize: '0.82rem', color: '#94a3b8', lineHeight: '1.4'}}>
                      <p style={{margin: 0}}>{aiResponse}</p>
                    </div>

                    <div style={{display: 'flex', gap: '0.5rem', flexWrap: 'wrap'}}>
                      <button className="btn btn-outline" style={{padding: '0.35rem 0.75rem', fontSize: '0.72rem'}} onClick={() => triggerAiQuery("Show low stock items")}>[Low stock]</button>
                      <button className="btn btn-outline" style={{padding: '0.35rem 0.75rem', fontSize: '0.72rem'}} onClick={() => triggerAiQuery("List recent documents")}>[Recent docs]</button>
                      <button className="btn btn-outline" style={{padding: '0.35rem 0.75rem', fontSize: '0.72rem'}} onClick={() => triggerAiQuery("CRM pipeline details")}>[CRM status]</button>
                    </div>
                  </div>
                  
                  <button className="btn btn-swap-action" style={{marginTop: '0.8rem'}} onClick={() => triggerAiQuery(aiPrompt || "Optimize workspace")}>
                    <span>{isTyping ? "Consulting..." : "Consult AI Brain"}</span>
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M12 2a10 10 0 100 20 10 10 0 000-20zM12 6v6l4 2" />
                    </svg>
                  </button>
                </div>
                
                {/* Products & Inventory Table */}
                <div className="dashboard-card assets-card">
                  <div className="card-header" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                    <h4>Products & Inventory</h4>
                    <button className="btn btn-primary" style={{padding: '0.4rem 0.8rem', fontSize: '0.75rem'}} onClick={() => setShowProductModal(true)}>+ Product</button>
                  </div>
                  <div className="table-wrapper">
                    <table className="assets-table">
                      <thead>
                        <tr>
                          <th>Name</th>
                          <th>Stock Level</th>
                          <th>Unit Price</th>
                          <th>Total Value</th>
                          <th>Status</th>
                        </tr>
                      </thead>
                      <tbody id="assets-table-body">
                        {products.map(p => (
                          <tr key={p.id} style={{backgroundColor: p.isNew ? 'rgba(16, 185, 129, 0.15)' : 'transparent', transition: 'background-color 0.8s ease'}}>
                            <td>
                              <div className="asset-name">
                                <span className="asset-symbol btc" style={{background: 'rgba(96, 165, 250, 0.15)', color: '#60a5fa'}}>📦</span>
                                <div className="asset-meta">
                                  <span className="asset-full-name">{p.name}</span>
                                  <span className="asset-short-name">ID: {p.id.toString().substring(0, 5)}</span>
                                </div>
                              </div>
                            </td>
                            <td>{p.quantity}</td>
                            <td>€{p.price.toFixed(2)}</td>
                            <td>€{p.value.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                            <td className="trend-cell" style={{color: p.alert === "Low Stock" ? '#ef4444' : '#10b981'}}>{p.alert}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
                
                {/* Allocation Repartition */}
                <div className="dashboard-card distribution-card">
                  <div className="card-header" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                    <h4>Workspace Data</h4>
                    <button className="btn btn-primary" style={{padding: '0.4rem 0.8rem', fontSize: '0.75rem'}} onClick={() => setShowCustomerModal(true)}>+ Customer</button>
                  </div>
                  <div className="repartition-content">
                    <div className="repartition-chart-wrapper">
                      <canvas id="repartitionChart"></canvas>
                    </div>
                    <div className="repartition-legend" id="repartition-legend"></div>
                  </div>
                </div>
              </div>
            </main>
          </div>
        </div>
      </section>

      {/* Partners Ticker */}
      <section className="partners-section">
        <div className="partners-container">
          <div className="partners-scroll-track" id="partners-track">
            {tools.concat(tools).map((t, idx) => (
              <div className="partner-logo-card" key={idx}>
                <div className="tool-icon-box">
                  {t.icon}
                </div>
                <span className="tool-label">{t.name}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Grid Section */}
      <section id="features" className="features-section scroll-reveal">
        <div className="container">
          <div className="features-header text-center">
            <span className="badge">ABOUT BLACK WINGS</span>
            <h2 className="section-title text-center">The future of workspace operations is here.</h2>
            <p className="section-desc text-center max-w-600">
              We provide cutting-edge AI tools to consolidate databases, stock alerts, CRM records, and document vector search.
            </p>
          </div>
          
          <div className="features-grid" style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '2rem'}}>
            {/* Card 1: Business Insights */}
            <div className="feature-card">
              <div className="feature-graphic-panel">
                <div style={{width: '90%', height: '80%', background: '#090d16', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.05)', padding: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.6rem'}}>
                  <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid rgba(255,255,255,0.03)', paddingBottom: '0.4rem'}}>
                    <span style={{fontSize: '0.65rem', color: '#64748b', fontWeight: 'bold'}}>Dashboard</span>
                    <span style={{width: '4px', height: '4px', borderRadius: '50%', background: '#10b981'}}></span>
                  </div>
                  <div style={{display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.4rem'}}>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '6px', padding: '0.3rem', textAlign: 'center'}}>
                      <div style={{fontSize: '0.45rem', color: '#64748b'}}>Revenue</div>
                      <div style={{fontSize: '0.65rem', color: '#ffffff', fontWeight: 'bold'}}>$24,430</div>
                      <div style={{fontSize: '0.4rem', color: '#10b981'}}>+12.5%</div>
                    </div>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '6px', padding: '0.3rem', textAlign: 'center'}}>
                      <div style={{fontSize: '0.45rem', color: '#64748b'}}>Orders</div>
                      <div style={{fontSize: '0.65rem', color: '#ffffff', fontWeight: 'bold'}}>1,243</div>
                      <div style={{fontSize: '0.4rem', color: '#10b981'}}>+8.2%</div>
                    </div>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '6px', padding: '0.3rem', textAlign: 'center'}}>
                      <div style={{fontSize: '0.45rem', color: '#64748b'}}>Customers</div>
                      <div style={{fontSize: '0.65rem', color: '#ffffff', fontWeight: 'bold'}}>2,541</div>
                      <div style={{fontSize: '0.4rem', color: '#10b981'}}>+15.3%</div>
                    </div>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '6px', padding: '0.3rem', textAlign: 'center'}}>
                      <div style={{fontSize: '0.45rem', color: '#64748b'}}>Profit</div>
                      <div style={{fontSize: '0.65rem', color: '#ffffff', fontWeight: 'bold'}}>$8,920</div>
                      <div style={{fontSize: '0.4rem', color: '#10b981'}}>+10.1%</div>
                    </div>
                  </div>
                  <div style={{display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '0.5rem', flexGrow: 1, alignItems: 'stretch'}}>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '8px', padding: '0.5rem', display: 'flex', flexDirection: 'column', justifyContent: 'space-between'}}>
                      <span style={{fontSize: '0.5rem', color: '#64748b'}}>Sales Overview</span>
                      <svg viewBox="0 0 100 45" width="100%" height="45" style={{overflow: 'visible'}}>
                        <defs>
                          <linearGradient id="salesGrad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#1e50ff" stopOpacity="0.25"/>
                            <stop offset="100%" stopColor="#1e50ff" stopOpacity="0"/>
                          </linearGradient>
                        </defs>
                        <path d="M0,35 Q15,32 30,22 T60,18 T90,8 T100,5" fill="none" stroke="#1e50ff" strokeWidth="2" strokeLinecap="round"/>
                        <path d="M0,35 Q15,32 30,22 T60,18 T90,8 T100,5 L100,45 L0,45 Z" fill="url(#salesGrad)"/>
                      </svg>
                    </div>
                    <div style={{background: 'rgba(255,255,255,0.01)', border: '1px solid rgba(255,255,255,0.03)', borderRadius: '8px', padding: '0.5rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '0.3rem'}}>
                      <span style={{fontSize: '0.5rem', color: '#64748b', alignSelf: 'flex-start'}}>Top Products</span>
                      <div style={{position: 'relative', width: '45px', height: '45px'}}>
                        <svg viewBox="0 0 36 36" width="45" height="45">
                          <circle cx="18" cy="18" r="15.9" fill="none" stroke="rgba(255,255,255,0.03)" strokeWidth="3.2"/>
                          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#06b6d4" strokeWidth="3.2" strokeDasharray="43 100" transform="rotate(-90 18 18)"/>
                        </svg>
                        <div style={{position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.6rem', fontWeight: 'bold', color: '#ffffff'}}>43%</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div className="feature-card-body">
                <div className="feature-badge-icon purple">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="18" y1="20" x2="18" y2="10"/>
                    <line x1="12" y1="20" x2="12" y2="4"/>
                    <line x1="6" y1="20" x2="6" y2="14"/>
                  </svg>
                </div>
                <div className="feature-card-text">
                  <h3>Business Insights</h3>
                  <p>Real-time dashboards and smart analytics to help you track performance and grow profitably.</p>
                </div>
                <button className="feature-arrow-btn">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="5" y1="12" x2="19" y2="12"/>
                    <polyline points="12 5 19 12 12 19"/>
                  </svg>
                </button>
              </div>
            </div>
            
            {/* Card 2: Smart Automations */}
            <div className="feature-card">
              <div className="feature-graphic-panel">
                <div style={{width: '90%', height: '80%', position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <svg viewBox="0 0 240 160" width="100%" height="100%">
                    <defs>
                      <linearGradient id="brainGrad" x1="0" y1="0" x2="1" y2="1">
                        <stop offset="0%" stopColor="#ec4899"/>
                        <stop offset="100%" stopColor="#8b5cf6"/>
                      </linearGradient>
                    </defs>
                    
                    {/* Glowing Center Brain Node */}
                    <circle cx="120" cy="80" r="22" fill="url(#brainGrad)" opacity="0.2"/>
                    <circle cx="120" cy="80" r="15" fill="url(#brainGrad)" style={{filter: 'drop-shadow(0 0 8px #ec4899)'}}/>
                    <path d="M117,76 c-1,0 -2,1 -2,2 c0,1 1,2 2,2 h6 c1,0 2,-1 2,-2 c0,-1 -1,-2 -2,-2 Z" fill="#ffffff"/>
                    <circle cx="120" cy="83" r="3" fill="#ffffff"/>
                    
                    {/* Left Inputs */}
                    <g transform="translate(15, 30)">
                      <rect width="64" height="24" rx="6" fill="#090d16" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                      <circle cx="12" cy="12" r="7" fill="rgba(16, 185, 129, 0.1)" stroke="#10b981" strokeWidth="1"/>
                      <path d="M9,9 h2.5 l1.5,3.5 h3" stroke="#10b981" strokeWidth="1" fill="none"/>
                      <text x="24" y="15" fill="#94a3b8" fontSize="6.5">New Order</text>
                    </g>
                    
                    <g transform="translate(45, 105)">
                      <rect width="64" height="24" rx="6" fill="#090d16" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                      <circle cx="12" cy="12" r="7" fill="rgba(249, 115, 22, 0.1)" stroke="#f97316" strokeWidth="1"/>
                      <rect x="9" y="9" width="6" height="6" fill="none" stroke="#f97316" strokeWidth="1"/>
                      <text x="24" y="15" fill="#94a3b8" fontSize="6.5">Check Stock</text>
                    </g>
                    
                    {/* Right Outputs */}
                    <g transform="translate(160, 20)">
                      <rect width="64" height="24" rx="6" fill="#090d16" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                      <circle cx="12" cy="12" r="7" fill="rgba(59, 130, 246, 0.1)" stroke="#3b82f6" strokeWidth="1"/>
                      <path d="M10,9 h4 v6 h-4 Z M10,11 h4 M10,13 h4" stroke="#3b82f6" strokeWidth="1" fill="none"/>
                      <text x="24" y="15" fill="#94a3b8" fontSize="6.5">Send Invoice</text>
                    </g>
                    
                    <g transform="translate(160, 68)">
                      <rect width="64" height="24" rx="6" fill="#090d16" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                      <circle cx="12" cy="12" r="7" fill="rgba(236, 72, 153, 0.1)" stroke="#ec4899" strokeWidth="1"/>
                      <path d="M12,8 v5 M10,10 h4" stroke="#ec4899" strokeWidth="1" fill="none"/>
                      <text x="24" y="15" fill="#94a3b8" fontSize="6.5">Notify Team</text>
                    </g>

                    <g transform="translate(125, 120)">
                      <rect width="64" height="24" rx="6" fill="#090d16" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                      <circle cx="12" cy="12" r="7" fill="rgba(168, 85, 247, 0.1)" stroke="#a855f7" strokeWidth="1"/>
                      <circle cx="12" cy="11" r="2.5" fill="none" stroke="#a855f7" strokeWidth="1"/>
                      <text x="24" y="15" fill="#94a3b8" fontSize="6.5">Update CRM</text>
                    </g>
                    
                    {/* Connecting Dotted Flow Lines */}
                    <path d="M79,42 H95 Q105,42 110,60" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="1" strokeDasharray="3 3"/>
                    <path d="M109,117 H114 Q120,117 120,102" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="1" strokeDasharray="3 3"/>
                    
                    <path d="M135,70 Q145,55 155,42 H160" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="1" strokeDasharray="3 3"/>
                    <path d="M135,80 H160" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="1" strokeDasharray="3 3"/>
                    <path d="M130,95 Q135,110 142,120 H157" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="1" strokeDasharray="3 3"/>
                  </svg>
                </div>
              </div>
              <div className="feature-card-body">
                <div className="feature-badge-icon pink">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
                  </svg>
                </div>
                <div className="feature-card-text">
                  <h3>Smart Automations</h3>
                  <p>Automate repetitive tasks and workflows across your business with AI-powered automation.</p>
                </div>
                <button className="feature-arrow-btn">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="5" y1="12" x2="19" y2="12"/>
                    <polyline points="12 5 19 12 12 19"/>
                  </svg>
                </button>
              </div>
            </div>
            
            {/* Card 3: Secure & Connected */}
            <div className="feature-card">
              <div className="feature-graphic-panel">
                <div style={{width: '90%', height: '80%', position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <svg viewBox="0 0 200 160" width="100%" height="100%">
                    <defs>
                      <linearGradient id="shieldGrad" x1="0" y1="0" x2="1" y2="1">
                        <stop offset="0%" stopColor="#f87171"/>
                        <stop offset="100%" stopColor="#ef4444"/>
                      </linearGradient>
                    </defs>
                    
                    {/* Orbit lines */}
                    <circle cx="100" cy="80" r="48" fill="none" stroke="rgba(255,255,255,0.03)" strokeWidth="1" strokeDasharray="4 4"/>
                    
                    {/* Glowing Shield in the Center */}
                    <circle cx="100" cy="80" r="28" fill="url(#shieldGrad)" opacity="0.08"/>
                    <path d="M100,64 c-6.5,0 -12,2 -15,5 v12 c0,9.5 6.5,15 15,17 c8.5,-2 15,-7.5 15,-17 v-12 c-3,-3 -8.5,-5 -15,-5 Z" fill="none" stroke="#ef4444" strokeWidth="2" style={{filter: 'drop-shadow(0 0 8px #ef4444)'}}/>
                    <rect x="97" y="76" width="6" height="5" rx="1" fill="#ffffff"/>
                    <path d="M98,76 v-2 c0,-1.1 0.9,-2 2,-2 c1.1,0 2,0.9 2,2 v2" fill="none" stroke="#ffffff" strokeWidth="1"/>

                    {/* Orbiting Nodes */}
                    {/* 1. Chat (Top-Left) */}
                    <g transform="translate(56, 42)">
                      <circle cx="8" cy="8" r="8" fill="#090d16" stroke="rgba(255,255,255,0.08)" strokeWidth="1"/>
                      <path d="M6,6 h4 v3 h-2 l-1.5,1.5 V9 H6 Z" stroke="#94a3b8" strokeWidth="0.8" fill="none"/>
                    </g>
                    {/* 2. Database (Top-Right) */}
                    <g transform="translate(128, 42)">
                      <circle cx="8" cy="8" r="8" fill="#090d16" stroke="rgba(255,255,255,0.08)" strokeWidth="1"/>
                      <ellipse cx="8" cy="6" rx="3.5" ry="1.2" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                      <path d="M4.5,6 v2.5 c0,0.7 1.5,1.2 3.5,1.2 c2,0 3.5,-0.5 3.5,-1.2 V6" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                      <path d="M4.5,8.5 v2.5 c0,0.7 1.5,1.2 3.5,1.2 c2,0 3.5,-0.5 3.5,-1.2 V8.5" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                    </g>
                    {/* 3. Document (Left) */}
                    <g transform="translate(42, 80)">
                      <circle cx="8" cy="8" r="8" fill="#090d16" stroke="rgba(255,255,255,0.08)" strokeWidth="1"/>
                      <rect x="5.5" y="5" width="5" height="6" rx="0.5" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                      <line x1="7" y1="7" x2="9" y2="7" stroke="#94a3b8" strokeWidth="0.8"/>
                      <line x1="7" y1="9" x2="9" y2="9" stroke="#94a3b8" strokeWidth="0.8"/>
                    </g>
                    {/* 4. Mail (Right) */}
                    <g transform="translate(142, 80)">
                      <circle cx="8" cy="8" r="8" fill="#090d16" stroke="rgba(255,255,255,0.08)" strokeWidth="1"/>
                      <rect x="5" y="5.5" width="6" height="5" rx="0.5" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                      <path d="M5,6.5 l3,2 l3,-2" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                    </g>
                    {/* 5. User (Bottom-Center) */}
                    <g transform="translate(92, 122)">
                      <circle cx="8" cy="8" r="8" fill="#090d16" stroke="rgba(255,255,255,0.08)" strokeWidth="1"/>
                      <circle cx="8" cy="6.5" r="2" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                      <path d="M5.5,11 c0,-1.3 1.1,-2.5 2.5,-2.5 c1.4,0 2.5,1.2 2.5,2.5" fill="none" stroke="#94a3b8" strokeWidth="0.8"/>
                    </g>
                  </svg>
                </div>
              </div>
              <div className="feature-card-body">
                <div className="feature-badge-icon red">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                    <path d="M7 11V7a5 5 0 0110 0v4"/>
                  </svg>
                </div>
                <div className="feature-card-text">
                  <h3>Secure & Connected</h3>
                  <p>Enterprise-grade security with role-based access and fully connected business modules.</p>
                </div>
                <button className="feature-arrow-btn">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="5" y1="12" x2="19" y2="12"/>
                    <polyline points="12 5 19 12 12 19"/>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Key Features Timeline */}
      <section className="key-features-section scroll-reveal">
        <div className="container">
          <div className="section-header">
            <div className="header-left">
              <span className="badge">OPERATIONS MANAGER</span>
              <h2 className="section-title">Key Capabilities</h2>
            </div>
            <div className="header-right">
              <p className="section-desc">
                Explore the core workflows that make Black Wings the definitive workspace consolidation framework.
              </p>
            </div>
          </div>
          
          <div className="key-features-timeline">
            <div className="timeline-row">
              <div className="timeline-number">01</div>
              <div className="timeline-content">
                <div className="timeline-left">
                  <h3>Optimize business workflows.</h3>
                  <p>Consolidate CRM, payment processing, stock parameters, and vector indexes into one unified state.</p>
                </div>
                <div className="timeline-right">
                  <button className="btn btn-white btn-signup">
                    Sign Up 
                    <span className="circle-arrow-wrapper">
                      <svg viewBox="0 0 24 24" width="12" height="12">
                        <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </span>
                  </button>
                </div>
              </div>
            </div>
            
            <div className="timeline-row">
              <div className="timeline-number">02</div>
              <div className="timeline-content">
                <div className="timeline-left">
                  <h3>Streamline risk management.</h3>
                  <p>Audit system commands and check file approvals prior to any vector mutations or outgoing updates.</p>
                </div>
                <div className="timeline-right"></div>
              </div>
            </div>

            <div className="timeline-row">
              <div className="timeline-number">03</div>
              <div className="timeline-content">
                <div className="timeline-left">
                  <h3>Enhance customer insights.</h3>
                  <p>Provide semantic RAG context boundaries when querying client profile histories and staff records.</p>
                </div>
                <div className="timeline-right">
                  <button className="btn btn-white btn-signup">
                    Sign Up 
                    <span className="circle-arrow-wrapper">
                      <svg viewBox="0 0 24 24" width="12" height="12">
                        <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Services Section */}
      <section id="services" className="services-section scroll-reveal">
        <div className="container">
          <div className="services-header text-center">
            <span className="badge">SERVICES</span>
            <h2 className="section-title">Tailored for every business need.</h2>
            <p className="section-desc max-w-600 mx-auto">
              Our AI solutions are crafted to resolve complex operational tasks with custom semantic vector models.
            </p>
          </div>
          
          <div className="services-rows">
            <div className="service-row-card">
              <div className="service-text-pane">
                <span className="service-tag">SERVICES</span>
                <h3>Startups & Agencies</h3>
                <p>Advanced RAG integrations for quick onboarding, document search indexing, and customer pipeline monitoring.</p>
              </div>
              <div className="service-graphic-pane">
                <div className="slider-graphic">
                  <div className="slider-track-visual">
                    <div className="slider-handle-visual"></div>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="service-row-card">
              <div className="service-text-pane">
                <span className="service-tag">SERVICES</span>
                <h3>Growing Workspaces</h3>
                <p>Adapts modular controls for inventory warehouses, staff teams, and multi-tenant secure storage spaces.</p>
              </div>
              <div className="service-graphic-pane">
                <div className="slider-graphic">
                  <div className="slider-track-visual">
                    <div className="slider-handle-visual" style={{left: '60%'}}></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Banner Section */}
      <section className="cta-banner scroll-reveal">
        <div className="container text-center">
          <h2 className="section-title">Scale with Black Wings.<br />Start your journey today.</h2>
          <div className="footer-cta-buttons">
            <button className="btn btn-primary btn-cta-start">Get Started</button>
            <a href="#features" className="btn btn-outline" style={{textDecoration: 'none'}}>Learn More</a>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <div className="container footer-grid">
          <div className="footer-brand-col">
            <a href="#" className="logo">
              <svg className="logo-icon" viewBox="-120 -120 240 240" width="32" height="32" style={{marginRight: '10px'}}>
                <g fill="url(#headerWingGrad)">
                  <use href="#loader-left-wing" />
                  <use href="#loader-left-wing" transform="scale(-1, 1)" />
                </g>
              </svg>
              <span>Black Wings</span>
            </a>
            <a href="mailto:contact@black-wings.com" className="footer-email">contact@black-wings.com</a>
          </div>
          
          <div className="footer-links-col">
            <h4>Menu</h4>
            <a href="#solutions">Solutions</a>
            <a href="#features">Features</a>
            <a href="#services">Services</a>
            <a href="#pricing">Pricing</a>
          </div>
          
          <div className="footer-links-col">
            <h4>Connect</h4>
            <a href="#" target="_blank" rel="noopener noreferrer">LinkedIn</a>
            <a href="#" target="_blank" rel="noopener noreferrer">Twitter</a>
            <a href="#" target="_blank" rel="noopener noreferrer">Facebook</a>
          </div>
        </div>
        
        <div className="container footer-bottom">
          <p>&copy; 2026 Black Wings. All rights reserved. Built with excellence.</p>
        </div>
      </footer>

      {/* --- Simulated Add Product Modal Dialog --- */}
      {showProductModal && (
        <div style={{position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', background: 'rgba(5, 7, 10, 0.85)', zIndex: 20000, display: 'flex', alignItems: 'center', justifyContent: 'center', backdropFilter: 'blur(10px)'}}>
          <div style={{background: '#0d1118', border: '1px solid var(--border-color)', borderRadius: '20px', padding: '2.5rem', width: '90%', maxWidth: '450px', boxShadow: '0 20px 50px rgba(0,0,0,0.5)'}}>
            <h3 style={{fontSize: '1.4rem', marginBottom: '1.5rem', color: '#ffffff'}}>Add Mock Product</h3>
            <form onSubmit={handleAddProduct} style={{display: 'flex', flexDirection: 'column', gap: '1.25rem'}}>
              <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem'}}>
                <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Product Name</label>
                <input 
                  type="text" 
                  value={newProdName}
                  onChange={e => setNewProdName(e.target.value)}
                  placeholder="e.g. Wireless Mouse" 
                  required
                  style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem'}}
                />
              </div>
              <div style={{display: 'flex', gap: '1rem'}}>
                <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem', flex: 1}}>
                  <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Quantity</label>
                  <input 
                    type="number" 
                    value={newProdQty}
                    onChange={e => setNewProdQty(e.target.value)}
                    placeholder="e.g. 50" 
                    required
                    min="1"
                    style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem', width: '100%'}}
                  />
                </div>
                <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem', flex: 1}}>
                  <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Unit Price (€)</label>
                  <input 
                    type="number" 
                    value={newProdPrice}
                    onChange={e => setNewProdPrice(e.target.value)}
                    placeholder="e.g. 29.99" 
                    required
                    step="0.01"
                    min="0.01"
                    style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem', width: '100%'}}
                  />
                </div>
              </div>
              <div style={{display: 'flex', gap: '1rem', marginTop: '1rem'}}>
                <button type="button" className="btn btn-outline" style={{flex: 1, padding: '0.6rem'}} onClick={() => setShowProductModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" style={{flex: 1, padding: '0.6rem'}}>Add Item</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* --- Simulated Add Customer Modal Dialog --- */}
      {showCustomerModal && (
        <div style={{position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', background: 'rgba(5, 7, 10, 0.85)', zIndex: 20000, display: 'flex', alignItems: 'center', justifyContent: 'center', backdropFilter: 'blur(10px)'}}>
          <div style={{background: '#0d1118', border: '1px solid var(--border-color)', borderRadius: '20px', padding: '2.5rem', width: '90%', maxWidth: '450px', boxShadow: '0 20px 50px rgba(0,0,0,0.5)'}}>
            <h3 style={{fontSize: '1.4rem', marginBottom: '1.5rem', color: '#ffffff'}}>Add Mock Customer</h3>
            <form onSubmit={handleAddCustomer} style={{display: 'flex', flexDirection: 'column', gap: '1.25rem'}}>
              <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem'}}>
                <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Customer Name</label>
                <input 
                  type="text" 
                  value={newCustName}
                  onChange={e => setNewCustName(e.target.value)}
                  placeholder="e.g. John Doe" 
                  required
                  style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem'}}
                />
              </div>
              <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem'}}>
                <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Company Name</label>
                <input 
                  type="text" 
                  value={newCustCompany}
                  onChange={e => setNewCustCompany(e.target.value)}
                  placeholder="e.g. Acme Corp" 
                  required
                  style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem'}}
                />
              </div>
              <div style={{display: 'flex', flexDirection: 'column', gap: '0.4rem'}}>
                <label style={{fontSize: '0.8rem', color: '#94a3b8'}}>Contract Value (€)</label>
                <input 
                  type="text" 
                  value={newCustValue}
                  onChange={e => setNewCustValue(e.target.value)}
                  placeholder="e.g. 15000" 
                  required
                  style={{background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '0.6rem 0.8rem', color: '#ffffff', outline: 'none', fontSize: '0.9rem'}}
                />
              </div>
              <div style={{display: 'flex', gap: '1rem', marginTop: '1rem'}}>
                <button type="button" className="btn btn-outline" style={{flex: 1, padding: '0.6rem'}} onClick={() => setShowCustomerModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" style={{flex: 1, padding: '0.6rem'}}>Add Client</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
