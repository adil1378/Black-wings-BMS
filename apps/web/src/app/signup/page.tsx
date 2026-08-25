"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useMemo, useState, useEffect, useRef } from "react";
import * as THREE from "three";

import {
  getAuthConfigurationMessage,
  getCurrentSessionSummary,
  signUpWithEmailPassword,
} from "@/lib/auth/auth-client";
import type { AuthActionResult } from "@/lib/auth/types";

export default function SignupPage() {
  const router = useRouter();
  const authConfigMessage = useMemo(() => getAuthConfigurationMessage(), []);

  // Real Form State
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [acceptTerms, setAcceptTerms] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<AuthActionResult | null>(null);

  // UI Interactive States
  const [showPassword, setShowPassword] = useState(false);

  // Three.js references for cleanups
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const animationFrameIdRef = useRef<number | null>(null);
  const geometriesRef = useRef<THREE.BufferGeometry[]>([]);
  const materialRef = useRef<THREE.Material | null>(null);

  // Initialize Three.js Background
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
    let prefersReducedMotion = motionPreference.matches;

    // Setup scene & camera
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.z = 10;

    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.25));
    renderer.setSize(window.innerWidth, window.innerHeight);
    rendererRef.current = renderer;

    // Create polyhedrons
    const geometries = [
      new THREE.IcosahedronGeometry(0.8, 0),
      new THREE.OctahedronGeometry(0.8, 0),
      new THREE.TetrahedronGeometry(0.8, 0),
    ];
    geometriesRef.current = geometries;

    const material = new THREE.MeshStandardMaterial({
      color: 0x3b82f6,
      roughness: 0.15,
      metalness: 0.85,
      side: THREE.DoubleSide,
    });
    materialRef.current = material;

    const meshes: THREE.Mesh[] = [];
    const count = 24;

    for (let i = 0; i < count; i++) {
      const geom = geometries[Math.floor(Math.random() * geometries.length)];
      const mesh = new THREE.Mesh(geom, material);
      
      mesh.position.set(
        (Math.random() - 0.5) * 18,
        (Math.random() - 0.5) * 12,
        (Math.random() - 0.5) * 15 - 5
      );
      
      mesh.rotation.set(
        Math.random() * Math.PI,
        Math.random() * Math.PI,
        Math.random() * Math.PI
      );

      const scale = 0.5 + Math.random() * 0.8;
      mesh.scale.set(scale, scale, scale);
      
      scene.add(mesh);
      meshes.push(mesh);
    }

    // Lights
    const ambientLight = new THREE.AmbientLight(0x0c1020, 1.5);
    scene.add(ambientLight);

    const spotlight = new THREE.DirectionalLight(0xffffff, 5.0);
    spotlight.position.set(-10, 10, 10);
    scene.add(spotlight);

    const blueLight = new THREE.DirectionalLight(0x3b82f6, 2.5);
    blueLight.position.set(10, -5, -5);
    scene.add(blueLight);

    // Animation variables
    let mouseX = 0;
    let mouseY = 0;

    const handleMouseMove = (e: MouseEvent) => {
      mouseX = (e.clientX / window.innerWidth) - 0.5;
      mouseY = (e.clientY / window.innerHeight) - 0.5;
    };

    let mouseListenerAttached = false;

    const setMouseTracking = (enabled: boolean) => {
      if (enabled && !mouseListenerAttached) {
        window.addEventListener("mousemove", handleMouseMove);
        mouseListenerAttached = true;
      } else if (!enabled && mouseListenerAttached) {
        window.removeEventListener("mousemove", handleMouseMove);
        mouseListenerAttached = false;
      }
    };

    const handleResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
      if (prefersReducedMotion) {
        renderer.render(scene, camera);
      }
    };
    window.addEventListener("resize", handleResize);

    // Render loop
    const stopAnimation = () => {
      if (animationFrameIdRef.current !== null) {
        cancelAnimationFrame(animationFrameIdRef.current);
        animationFrameIdRef.current = null;
      }
    };

    const animate = () => {
      if (prefersReducedMotion) {
        animationFrameIdRef.current = null;
        renderer.render(scene, camera);
        return;
      }

      meshes.forEach((mesh, index) => {
        mesh.rotation.x += 0.003 + (index * 0.0001);
        mesh.rotation.y += 0.004 + (index * 0.0001);
        mesh.position.y += Math.sin(Date.now() * 0.001 + index) * 0.002;
      });

      camera.position.x += (mouseX * 4 - camera.position.x) * 0.05;
      camera.position.y += (-mouseY * 4 - camera.position.y) * 0.05;
      camera.lookAt(scene.position);
      renderer.render(scene, camera);
      animationFrameIdRef.current = requestAnimationFrame(animate);
    };

    const applyMotionPreference = (reduceMotion: boolean) => {
      prefersReducedMotion = reduceMotion;
      meshes.forEach((mesh, index) => {
        mesh.visible = !reduceMotion || index < 6;
      });
      setMouseTracking(!reduceMotion);
      stopAnimation();
      if (reduceMotion) {
        renderer.render(scene, camera);
      } else {
        animate();
      }
    };

    const handleMotionPreferenceChange = (event: MediaQueryListEvent) => {
      applyMotionPreference(event.matches);
    };

    motionPreference.addEventListener("change", handleMotionPreferenceChange);
    applyMotionPreference(prefersReducedMotion);

    // Cleanup callback
    return () => {
      stopAnimation();
      motionPreference.removeEventListener("change", handleMotionPreferenceChange);
      window.removeEventListener("resize", handleResize);
      setMouseTracking(false);

      geometries.forEach(g => g.dispose());
      material.dispose();
      renderer.dispose();
    };
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setResult(null);

    if (authConfigMessage) {
      setResult({ ok: false, message: authConfigMessage });
      return;
    }

    // Client-side validations for Name & Terms acceptance
    if (!fullName.trim()) {
      setResult({ ok: false, message: "Full Name is required." });
      return;
    }

    if (password !== confirmPassword) {
      setResult({ ok: false, message: "Passwords do not match." });
      return;
    }

    if (!acceptTerms) {
      setResult({ ok: false, message: "You must accept the terms and conditions." });
      return;
    }

    setIsSubmitting(true);
    try {
      // Name is collected for UI design completeness but not passed to preserve API signature
      const signUpResult = await signUpWithEmailPassword({ email, password });

      if (signUpResult.ok) {
        const session = await getCurrentSessionSummary();
        if (session.authenticated) {
          setResult({
            ok: true,
            message: "Account created. Continue with business setup.",
          });
          router.replace("/business-profile");
          return;
        }

        setResult({
          ok: true,
          message:
            "Account created. Confirm your email if prompted, then sign in to finish business setup.",
        });
        return;
      }

      setResult(signUpResult);
    } catch {
      setResult({
        ok: false,
        message: "Could not create your account right now. Please try again.",
      });
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="black-wings-premium-auth">
      {/* Visual Backdrops */}
      <div className="bg-gradient-backdrop" />
      <canvas ref={canvasRef} id="bg-canvas" />

      {/* Auth Shell Layout */}
      <div className="auth-wrapper">
        {/* Navigation Indicator banner */}
        <div className="workspace-banner">
          Black Wings Workspace Security Gate
        </div>

        {/* Center alignment card */}
        <div className="auth-card-container">
          <div className="auth-card">
            
            {/* Logo treatment */}
            <div className="auth-logo-header">
              <svg className="auth-logo-svg" viewBox="-120 -120 240 240" width="34" height="34" style={{marginRight: '8px'}}>
                <defs>
                  <linearGradient id="authWingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#60a5fa" />
                    <stop offset="100%" stopColor="#3b82f6" />
                  </linearGradient>
                </defs>
                <g fill="url(#authWingGrad)">
                  <g id="auth-left-wing">
                    <path d="M -14,18 C -26,16 -34,10 -46,20 C -39,22 -31,24 -24,26 C -17,27 -15,24 -14,18 Z" />
                    <path d="M -20,4 C -34,2 -46,-4 -60,0 C -53,4 -46,8 -38,12 C -29,15 -23,12 -20,4 Z" />
                    <path d="M -24,-10 C -42,-14 -58,-22 -72,-20 C -66,-15 -58,-10 -50,-6 C -39,-2 -30,-4 -24,-10 Z" />
                    <path d="M -26,-22 C -46,-28 -66,-38 -82,-40 C -76,-33 -66,-26 -56,-20 C -44,-14 -32,-16 -26,-22 Z" />
                    <path d="M -26,-32 C -48,-40 -70,-52 -90,-60 C -85,-52 -74,-42 -63,-35 C -50,-28 -34,-28 -26,-32 Z" />
                    <path d="M -25,-42 C -50,-52 -75,-68 -95,-80 C -90,-72 -80,-60 -68,-52 C -54,-44 -36,-39 -25,-42 Z" />
                    <path d="M -20,-50 C -45,-62 -70,-80 -95,-100 C -93,-90 -83,-75 -70,-65 C -55,-55 -35,-48 -20,-50 Z" />
                  </g>
                  <use href="#auth-left-wing" transform="scale(-1, 1)" />
                </g>
              </svg>
              <div className="auth-logo-text">
                <h3>Black Wings</h3>
                <p>AI Business Operating System</p>
              </div>
            </div>

            {/* If design success is active, show the email verification success panel */}
            {result && result.ok ? (
              <div className="auth-success-panel">
                <div className="success-icon-shell">
                  <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" strokeWidth="2">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h2>Verify your email</h2>
                <p className="success-message">{result.message}</p>
                <div className="verification-details-block">
                  <p>We&apos;ve sent a link to your address. Please click the link to activate your workspace credentials.</p>
                </div>
                <div className="success-actions">
                  <Link href="/login" className="btn-auth-redirect-success">
                    Return to Sign In
                  </Link>
                </div>
              </div>
            ) : (
              <>
                {/* Heading text */}
                <div className="auth-heading">
                  <h2>Create Account</h2>
                  <p>Register workspace user credentials</p>
                </div>

                {/* Sign up form */}
                <form onSubmit={handleSubmit} className="auth-form">
                  {authConfigMessage && (
                    <div className="auth-alert alert-warn">
                      {authConfigMessage}
                    </div>
                  )}

                  {result && !result.ok && (
                    <div className="auth-alert alert-error">
                      <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
                      </svg>
                      <span>{result.message}</span>
                    </div>
                  )}

                  {/* Full Name Input (Design only) */}
                  <div className="auth-field">
                    <label htmlFor="fullName">Full Name</label>
                    <input
                      id="fullName"
                      type="text"
                      placeholder="Adil"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      required
                    />
                  </div>

                  {/* Email Input */}
                  <div className="auth-field">
                    <label htmlFor="email">Email Address</label>
                    <input
                      id="email"
                      type="email"
                      placeholder="name@business.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      autoComplete="email"
                      required
                    />
                  </div>

                  {/* Password Input */}
                  <div className="auth-field">
                    <label htmlFor="password">Password</label>
                    <div className="password-input-wrapper">
                      <input
                        id="password"
                        type={showPassword ? "text" : "password"}
                        placeholder="••••••••"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        autoComplete="new-password"
                        required
                      />
                      <button
                        type="button"
                        className="password-toggle-btn"
                        onClick={() => setShowPassword(!showPassword)}
                        aria-label={showPassword ? "Hide password" : "Show password"}
                      >
                        {showPassword ? "Hide" : "Show"}
                      </button>
                    </div>
                  </div>

                  {/* Confirm Password Input */}
                  <div className="auth-field">
                    <label htmlFor="confirmPassword">Confirm Password</label>
                    <input
                      id="confirmPassword"
                      type={showPassword ? "text" : "password"}
                      placeholder="••••••••"
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      autoComplete="new-password"
                      required
                    />
                  </div>

                  {/* Terms acceptance checkbox */}
                  <div className="auth-options">
                    <label className="checkbox-container">
                      <input
                        type="checkbox"
                        checked={acceptTerms}
                        onChange={(e) => setAcceptTerms(e.target.checked)}
                        required
                      />
                      <span className="checkmark" />
                      <span className="checkbox-label text-muted">
                        I accept the <a href="#terms" className="terms-link">Terms of Service</a>
                      </span>
                    </label>
                  </div>

                  {/* Action submit button */}
                  <button
                    type="submit"
                    className="btn-auth-submit"
                    disabled={isSubmitting}
                  >
                    {isSubmitting ? (
                      <span className="spinner-wrapper">
                        <span className="spinner" />
                        <span>Registering workspace...</span>
                      </span>
                    ) : (
                      "Sign Up"
                    )}
                  </button>

                  {/* Redirect link to login */}
                  <div className="auth-footer-redirect">
                    <span className="text-muted">Already registered? </span>
                    <Link href="/login" className="redirect-link">
                      Sign in
                    </Link>
                  </div>
                </form>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Styled JSX Elements */}
      <style jsx global>{`
        .black-wings-premium-auth {
          position: relative;
          min-height: 100vh;
          width: 100vw;
          overflow-x: hidden;
          background: transparent;
          color: #ffffff;
          font-family: 'Outfit', sans-serif;
        }

        .black-wings-premium-auth .bg-gradient-backdrop {
          position: fixed;
          top: 0;
          left: 0;
          width: 100vw;
          height: 100vh;
          background: radial-gradient(circle at 50% 0%, #0d1527 0%, #070a0f 65%, #020406 100%);
          z-index: -10;
          pointer-events: none;
        }

        .black-wings-premium-auth #bg-canvas {
          position: fixed;
          top: 0;
          left: 0;
          width: 100vw;
          height: 100vh;
          z-index: -5;
          pointer-events: none;
        }

        .black-wings-premium-auth .auth-wrapper {
          display: flex;
          flex-direction: column;
          min-height: 100vh;
        }

        .black-wings-premium-auth .workspace-banner {
          background: rgba(30, 80, 255, 0.15);
          border-bottom: 1px solid rgba(59, 130, 246, 0.2);
          color: #93c5fd;
          font-size: 0.72rem;
          font-weight: 600;
          text-align: center;
          padding: 0.5rem 1rem;
          letter-spacing: 0.15em;
          text-transform: uppercase;
        }

        .black-wings-premium-auth .auth-card-container {
          flex: 1;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 2.5rem 1.5rem;
        }

        .black-wings-premium-auth .auth-card {
          background: rgba(13, 17, 24, 0.45);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 24px;
          backdrop-filter: blur(16px);
          -webkit-backdrop-filter: blur(16px);
          box-shadow: 0 30px 60px rgba(0, 0, 0, 0.5), 0 0 50px rgba(59, 130, 246, 0.08);
          width: 100%;
          max-width: 440px;
          padding: 2.5rem;
          transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .black-wings-premium-auth .auth-logo-header {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          margin-bottom: 2rem;
        }

        .black-wings-premium-auth .auth-logo-svg {
          color: #3b82f6;
          animation: logo-rotate 6s infinite ease-in-out;
        }

        @keyframes logo-rotate {
          0%, 100% { transform: rotate(0deg); }
          50% { transform: rotate(12deg); }
        }

        .black-wings-premium-auth .auth-logo-shell {
          display: flex;
          align-items: center;
          justify-content: center;
          width: 38px;
          height: 38px;
          flex-shrink: 0;
        }

        .black-wings-premium-auth .auth-logo-image {
          width: 100%;
          height: 100%;
          object-fit: contain;
        }

        .black-wings-premium-auth .auth-logo-text h3 {
          font-size: 0.85rem;
          font-weight: 600;
          color: #ffffff;
          margin: 0;
          line-height: 1.2;
        }

        .black-wings-premium-auth .auth-logo-text p {
          font-size: 0.65rem;
          color: #94a3b8;
          margin: 0;
        }

        .black-wings-premium-auth .auth-heading {
          margin-bottom: 2.2rem;
        }

        .black-wings-premium-auth .auth-heading h2 {
          font-size: 1.8rem;
          font-weight: 600;
          color: #ffffff;
          margin: 0 0 0.4rem 0;
          letter-spacing: -0.02em;
        }

        .black-wings-premium-auth .auth-heading p {
          font-size: 0.88rem;
          color: #94a3b8;
          margin: 0;
        }

        .black-wings-premium-auth .auth-form {
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
        }

        .black-wings-premium-auth .auth-field {
          display: flex;
          flex-direction: column;
          gap: 0.45rem;
        }

        .black-wings-premium-auth .auth-field label {
          font-size: 0.82rem;
          font-weight: 500;
          color: #cbd5e1;
        }

        .black-wings-premium-auth .auth-field input {
          width: 100%;
          background: rgba(255, 255, 255, 0.02);
          border: 1px solid rgba(255, 255, 255, 0.08);
          color: #ffffff;
          padding: 0.85rem 1rem;
          border-radius: 12px;
          font-size: 0.9rem;
          outline: none;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .black-wings-premium-auth .auth-field input:focus {
          border-color: #3b82f6;
          box-shadow: 0 0 10px rgba(59, 130, 246, 0.25);
          background: rgba(59, 130, 246, 0.02);
        }

        .black-wings-premium-auth .password-input-wrapper {
          position: relative;
          display: flex;
          align-items: center;
          width: 100%;
        }

        .black-wings-premium-auth .password-input-wrapper input {
          padding-right: 3.2rem;
        }

        .black-wings-premium-auth .password-toggle-btn {
          position: absolute;
          right: 1rem;
          background: transparent;
          border: none;
          color: #94a3b8;
          font-size: 0.78rem;
          font-weight: 500;
          cursor: pointer;
          transition: color 0.2s ease;
        }

        .black-wings-premium-auth .password-toggle-btn:hover {
          color: #ffffff;
        }

        .black-wings-premium-auth .auth-options {
          display: flex;
          align-items: center;
          margin-top: 0.2rem;
        }

        .black-wings-premium-auth .checkbox-container {
          display: flex;
          align-items: center;
          position: relative;
          padding-left: 1.8rem;
          cursor: pointer;
          font-size: 0.82rem;
          user-select: none;
        }

        .black-wings-premium-auth .checkbox-container input {
          position: absolute;
          opacity: 0;
          cursor: pointer;
          height: 0;
          width: 0;
        }

        .black-wings-premium-auth .checkmark {
          position: absolute;
          top: 50%;
          left: 0;
          transform: translateY(-50%);
          height: 16px;
          width: 16px;
          background-color: rgba(255, 255, 255, 0.02);
          border: 1px solid rgba(255, 255, 255, 0.12);
          border-radius: 4px;
          transition: all 0.2s ease;
        }

        .black-wings-premium-auth .checkbox-container:hover input ~ .checkmark {
          border-color: #3b82f6;
        }

        .black-wings-premium-auth .checkbox-container input:checked ~ .checkmark {
          background-color: #3b82f6;
          border-color: #3b82f6;
        }

        .black-wings-premium-auth .checkmark:after {
          content: "";
          position: absolute;
          display: none;
        }

        .black-wings-premium-auth .checkbox-container input:checked ~ .checkmark:after {
          display: block;
        }

        .black-wings-premium-auth .checkbox-container .checkmark:after {
          left: 5px;
          top: 2px;
          width: 4px;
          height: 8px;
          border: solid white;
          border-width: 0 2px 2px 0;
          transform: rotate(45deg);
        }

        .black-wings-premium-auth .terms-link {
          color: #60a5fa;
          text-decoration: none;
          transition: color 0.2s ease;
        }

        .black-wings-premium-auth .terms-link:hover {
          color: #3b82f6;
        }

        .black-wings-premium-auth .text-muted {
          color: #94a3b8;
        }

        .black-wings-premium-auth .btn-auth-submit {
          width: 100%;
          background: #ffffff;
          color: #000000;
          border: none;
          padding: 0.9rem 1.5rem;
          border-radius: 12px;
          font-size: 0.92rem;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          margin-top: 0.5rem;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .black-wings-premium-auth .btn-auth-submit:hover:not(:disabled) {
          background: #3b82f6;
          color: #ffffff;
          transform: translateY(-1.5px);
          box-shadow: 0 10px 20px rgba(59, 130, 246, 0.25);
        }

        .black-wings-premium-auth .btn-auth-submit:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }

        .black-wings-premium-auth .spinner-wrapper {
          display: flex;
          align-items: center;
          gap: 0.6rem;
        }

        .black-wings-premium-auth .spinner {
          width: 16px;
          height: 16px;
          border: 2px solid rgba(0, 0, 0, 0.1);
          border-top-color: currentColor;
          border-radius: 50%;
          animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
          to {
            transform: rotate(360deg);
          }
        }

        .black-wings-premium-auth .redirect-link:hover {
          color: #60a5fa;
          border-color: #60a5fa;
        }

        .black-wings-premium-auth .auth-alert {
          display: flex;
          align-items: flex-start;
          gap: 0.6rem;
          padding: 0.85rem 1rem;
          border-radius: 12px;
          font-size: 0.82rem;
          line-height: 1.4;
        }

        .black-wings-premium-auth .alert-warn {
          background: rgba(217, 119, 6, 0.1);
          border: 1px solid rgba(217, 119, 6, 0.25);
          color: #f59e0b;
        }

        .black-wings-premium-auth .alert-error {
          background: rgba(244, 63, 94, 0.1);
          border: 1px solid rgba(244, 63, 94, 0.25);
          color: #f43f5e;
        }

        /* Success screen styles */
        .black-wings-premium-auth .auth-success-panel {
          display: flex;
          flex-direction: column;
          align-items: center;
          text-align: center;
          padding: 1rem 0;
        }

        .black-wings-premium-auth .success-icon-shell {
          color: #10b981;
          background: rgba(16, 185, 129, 0.1);
          border: 1px solid rgba(16, 185, 129, 0.2);
          width: 64px;
          height: 64px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: 1.8rem;
          box-shadow: 0 0 20px rgba(16, 185, 129, 0.15);
        }

        .black-wings-premium-auth .auth-success-panel h2 {
          font-size: 1.8rem;
          font-weight: 600;
          color: #ffffff;
          margin: 0 0 0.8rem 0;
          letter-spacing: -0.02em;
        }

        .black-wings-premium-auth .success-message {
          font-size: 0.9rem;
          color: #10b981;
          margin-bottom: 1.5rem;
          font-weight: 500;
          line-height: 1.4;
        }

        .black-wings-premium-auth .verification-details-block {
          background: rgba(255, 255, 255, 0.02);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 12px;
          padding: 1.2rem;
          font-size: 0.85rem;
          color: #94a3b8;
          line-height: 1.5;
          margin-bottom: 2rem;
          max-width: 320px;
        }

        .black-wings-premium-auth .btn-auth-redirect-success {
          display: inline-block;
          background: #ffffff;
          color: #000000;
          border: none;
          padding: 0.9rem 1.8rem;
          border-radius: 12px;
          font-size: 0.9rem;
          font-weight: 600;
          text-decoration: none;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .black-wings-premium-auth .btn-auth-redirect-success:hover {
          background: #3b82f6;
          color: #ffffff;
          transform: translateY(-1.5px);
          box-shadow: 0 10px 20px rgba(59, 130, 246, 0.25);
        }

        /* Responsive */
        @media (max-width: 640px) {
          .black-wings-premium-auth .auth-card {
            padding: 1.8rem;
          }
          .black-wings-premium-auth .auth-heading h2 {
            font-size: 1.5rem;
          }
        }
      `}</style>
    </main>
  );
}
