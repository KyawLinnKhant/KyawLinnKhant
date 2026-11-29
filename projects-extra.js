window.PROJECTS = window.PROJECTS || {};

/* ─────────────────────────────────────────────────────────
   PiperWipe: contact-aware wiping on a 6-DOF AgileX Piper
───────────────────────────────────────────────────────── */
window.PROJECTS["piperwipe"] = {
  title: "PiperWipe: Contact-Aware Wiping on a 6-DOF Arm",
  status: "Completed",
  cover: "src/piperwipe/wipe_rviz.webp",
  tags: ["ROS 2 Humble", "MoveIt 2", "Python", "NumPy", "Force control", "Coverage planning"],
  desc: "End-to-end kitchen-cleaning manipulator on a 6-DOF AgileX Piper: kinematics and reachability, then coverage path planning, then contact-aware force control. Three self-contained sections, each with code, plots and a write-up.",
  sections: [
    {
      heading: "Demo",
      video: "https://www.youtube.com/embed/7buQRrrkuFw",
      content: `<figure><img src="src/piperwipe/wipe_rviz.webp" alt="RViz playback of the wipe"><figcaption>RViz playback of the joint trajectories executing against the live MoveIt 2 kitchen scene.</figcaption></figure>`
    },
    {
      heading: "At a glance",
      content: `
        <table>
          <thead><tr><th>Section</th><th>Question</th><th>Headline result</th></tr></thead>
          <tbody>
            <tr><td>1. Kinematics and reachability</td><td>Where can and can't the arm reach?</td><td><strong>74%</strong> of the 60×60 cm countertop patch reachable; <strong>53%</strong> of the 60×90 cm mirror reachable (top half out of reach)</td></tr>
            <tr><td>2. Coverage path planning</td><td>How do we wipe the surfaces respecting reach, obstacles and overlap?</td><td>Countertop snake raster with an in-plane faucet roundabout; mirror hybrid of horizontal raster, vertical sides and roundabout</td></tr>
            <tr><td>3. Contact-aware wiping control</td><td>How do we hold target force without crashing into things?</td><td><strong>99.1%</strong> of force-mode samples in band on both surfaces</td></tr>
          </tbody>
        </table>`
    },
    {
      heading: "Reachability",
      content: `
        <p>The arm base sits on the front edge of the countertop, facing the mirror. For every 2 cm cell, collision-aware IK runs over a 5-pitch × 12-yaw orientation lattice, and the cell counts as reachable if any pose solves.</p>
        <figure><img src="src/piperwipe/reachability_heatmap.png" alt="Countertop reachability heatmap"><figcaption>Countertop at 2 cm: 74% of cells reachable.</figcaption></figure>
        <figure><img src="src/piperwipe/reachability_mirror_heatmap.png" alt="Mirror reachability heatmap"><figcaption>Mirror at 2 cm: 53% of cells reachable; the top of the mirror is out of vertical reach.</figcaption></figure>`
    },
    {
      heading: "Coverage paths",
      content: `
        <figure><img src="src/piperwipe/countertop_raster.png" alt="Countertop snake raster"><figcaption>Snake raster from back to front, with an in-plane arc around the faucet keep-out.</figcaption></figure>
        <figure><img src="src/piperwipe/mirror_arcs.png" alt="Mirror hybrid wipe"><figcaption>Mirror: horizontal raster on top, vertical strips each side of the faucet, a roundabout between them.</figcaption></figure>
        <figure><img src="src/piperwipe/coverage_metrics.png" alt="Coverage, path length and time"></figure>`
    },
    {
      heading: "Force tracking and obstacle handling",
      content: `
        <p>The controller wraps an admittance-style PI law around the surface-normal force, with a state machine for <code>APPROACH</code>, <code>FORCE</code>, <code>BACKOFF</code> and <code>OBSTACLE_AVOID</code>. The force sensor is simulated with a Hooke's-law contact model, so no hardware is needed.</p>
        <figure><img src="src/piperwipe/countertop_tracking.png" alt="Countertop force tracking"><figcaption>Countertop: 99.1% of force-mode samples in band (target 10 N ± 2 N).</figcaption></figure>
        <figure><img src="src/piperwipe/mirror_tracking.png" alt="Mirror force tracking"><figcaption>Mirror: 99.1% in band (target 6 N ± 1.5 N).</figcaption></figure>
        <figure><img src="src/piperwipe/obstacle_event_closeup.png" alt="Obstacle event close-up"><figcaption>A naive trajectory runs the tool through the faucet on purpose, so the controller's obstacle-avoid mode fires.</figcaption></figure>
        <figure><img src="src/piperwipe/wiping_demo.gif" alt="Animated wiping demo with live force gauge"></figure>`
    },
    {
      heading: "Design highlights",
      content: `
        <ul>
          <li><strong>One IK solver, used everywhere.</strong> An <code>IKSolver</code> class wraps MoveIt 2's <code>/compute_ik</code> with a surface-aware orientation composer and a pitch/yaw lattice, and the coverage planner reuses it directly.</li>
          <li><strong>Joint continuity by IK seeding.</strong> Each IK call is seeded with the previous waypoint's solution, which removes elbow and wrist flips between waypoints.</li>
          <li><strong>Obstacle handling at two layers.</strong> The planner routes around known obstacles in-plane; the controller arcs over anything that wasn't in the planning scene.</li>
          <li><strong>Two coverage metrics.</strong> Coverage is reported against the full surface and against the reachable area.</li>
        </ul>`
    },
    { heading: "GitHub", content: `<p><a href="https://github.com/KyawLinnKhant/PiperWipe" target="_blank" rel="noopener">github.com/KyawLinnKhant/PiperWipe</a></p>` }
  ]
};

/* ─────────────────────────────────────────────────────────
   HRC-ARMS: dual-arm human-robot collaboration workcell
───────────────────────────────────────────────────────── */
window.PROJECTS["hrc-arms"] = {
  title: "HRC-ARMS: Dual-Arm Collaborative Workcell",
  status: "In progress (Phase 1)",
  cover: "assets/cards/hrc-arms.jpg",
  tags: ["ROS 2 Humble", "MoveIt 2", "MuJoCo", "UR5e", "PyTorch", "LSTM", "Moondream2", "Whisper", "Phi-3"],
  desc: "A dual-arm human-robot-collaboration workcell in ROS 2, MoveIt 2 and MuJoCo where two UR5e cobots perform a coordinated bimanual sort task while a human operator works alongside them. CPU-only and on-device, with no paid APIs or cloud calls.",
  sections: [
    {
      heading: "The idea",
      content: `
        <p>The left arm picks coloured cubes from a side table and hands them across to the right arm in mid-air with a perpendicular grasp. The right arm stacks them into a 4-section cabinet, each section in a different pattern: blue as a row of 5, yellow as a 3-2-1 pyramid, pink as a 4-cube tower, purple as a 2×2 base with one on top.</p>
        <p>The cell has ISO-aligned safety infrastructure (floor zones, light curtain, scanner cones, signage) and is designed for anticipatory safety: a small LSTM predicts the operator's path 1 to 2 seconds ahead so the arms slow down before the operator reaches the stop zone. Commands are spoken (Whisper-tiny into a Phi-3-mini intent parser) and objects are found with an open-vocabulary model (Moondream2 on CPU).</p>`
    },
    {
      heading: "Architecture",
      content: `
        <p>Arms are driven by MoveIt 2 in plan-only mode, while the cubes are physics-simulated in MuJoCo: gravity, friction, and gripper, cube and shelf contact. That keeps the demo light on a CPU-only machine while still proving contact-rich manipulation where it matters.</p>
        <table>
          <thead><tr><th>Layer</th><th>Tool</th></tr></thead>
          <tbody>
            <tr><td>Middleware</td><td>Ubuntu 22.04, ROS 2 Humble</td></tr>
            <tr><td>Physics (workpiece only)</td><td>MuJoCo, headless, 500 Hz</td></tr>
            <tr><td>Motion planning</td><td>MoveIt 2 (OMPL, RRTConnect), plan-only</td></tr>
            <tr><td>Vision-language</td><td>Moondream2 1.6B (int8)</td></tr>
            <tr><td>Speech and intent</td><td>whisper.cpp (tiny.en), Phi-3-mini via Ollama</td></tr>
            <tr><td>Trajectory prediction</td><td>Custom LSTM, about 10K parameters</td></tr>
          </tbody>
        </table>`
    },
    {
      heading: "Roadmap",
      content: `
        <table>
          <thead><tr><th>Phase</th><th>Scope</th><th>Status</th></tr></thead>
          <tbody>
            <tr><td>0</td><td>Plan: hardware, stack, testable claims</td><td>Done</td></tr>
            <tr><td>1</td><td>Workcell, MoveIt config, MuJoCo sidecar, 4-section stacking demo</td><td>In progress</td></tr>
            <tr><td>2</td><td>Safety zones, e-stop, walking operator</td><td>Not started</td></tr>
            <tr><td>3</td><td>Anticipatory safety with the LSTM predictor</td><td>Not started</td></tr>
            <tr><td>4</td><td>Moondream2 grounding, Whisper and Phi-3 intent parser</td><td>Not started</td></tr>
            <tr><td>5</td><td>Task planner and benchmark: anticipatory against reactive and halt-only</td><td>Not started</td></tr>
          </tbody>
        </table>`
    },
    { heading: "GitHub", content: `<p><a href="https://github.com/KyawLinnKhant/hrc-arms" target="_blank" rel="noopener">github.com/KyawLinnKhant/hrc-arms</a></p>` }
  ]
};

/* ─────────────────────────────────────────────────────────
   D-FINE + DeepSORT people tracking
───────────────────────────────────────────────────────── */
window.PROJECTS["dfine-deepsort"] = {
  title: "D-FINE + DeepSORT People Tracking",
  status: "Completed",
  cover: "assets/cards/dfine-deepsort.jpg",
  tags: ["PyTorch", "Transformers", "OpenCV", "D-FINE", "DeepSORT", "YOLO", "Supervision"],
  desc: "A computer vision pipeline for camera footage: the open-source D-FINE detector (HGNetv2 backbone) finds people in every frame, DeepSORT gives each person a persistent ID across frames, and the results are exported as annotated videos with trails and a heatmap.",
  sections: [
    {
      heading: "Project Overview",
      content: `
        <p>Built as a data science technical test on a sequence of camera frames: deploy an open-source detector from GitHub, run it on every frame, track the people it finds, and explain the trade-offs.</p>
        <ul>
          <li>Ran <strong>D-FINE</strong> on every frame and drew custom bounding boxes on the first and last frames.</li>
          <li>Exported the detections on every frame as a video.</li>
          <li>Added <strong>DeepSORT</strong> tracking: each person keeps a unique ID, with a distinct colour per ID.</li>
          <li>Drew <strong>trajectory trails</strong> to show each person's movement history, exported as a second video.</li>
          <li>Built an alternative <strong>heatmap</strong> with YOLO and Supervision.</li>
        </ul>`
    },
    {
      heading: "Why this pairing",
      content: `<p>D-FINE gives strong person detections across scale, pose and partial occlusion. DeepSORT combines motion prediction with appearance embeddings, so identities hold when people cross paths or overlap. Together they balance per-frame accuracy with stability over time.</p>`
    },
    {
      heading: "Crowds and broken timestamps",
      content: `
        <ul>
          <li><strong>Large crowds:</strong> the main risks are heavy occlusion and ID switches; appearance embeddings, tuned association thresholds and trails keep identities readable.</li>
          <li><strong>Corrupted metadata:</strong> when the video reports the wrong duration, timestamps can be rebuilt from frame index and nominal frame rate, then anchored to external logs or on-screen time overlays where available.</li>
        </ul>`
    },
    { heading: "GitHub", content: `<p><a href="https://github.com/KyawLinnKhant/TicTag_DataScienceTT" target="_blank" rel="noopener">github.com/KyawLinnKhant/TicTag_DataScienceTT</a></p>` }
  ]
};

/* ─────────────────────────────────────────────────────────
   CIFAR-10 CNN + Webots robot controller
───────────────────────────────────────────────────────── */
window.PROJECTS["cifar10-webots"] = {
  title: "CIFAR-10 CNN + Webots Robot Controller",
  status: "Completed",
  cover: "assets/cards/cifar10-webots.jpg",
  tags: ["TensorFlow", "Keras", "CNN", "Python", "Webots", "OpenCV"],
  desc: "Two pieces of university coursework: a convolutional neural network in Keras that classifies the CIFAR-10 image set, and a Webots controller for an e-puck robot that avoids obstacles with Braitenberg-style steering.",
  sections: [
    {
      heading: "CIFAR-10 image classifier",
      content: `
        <p>CIFAR-10 has 60,000 small colour images in 10 classes: 50,000 for training and 10,000 for testing.</p>
        <ul>
          <li><strong>Model:</strong> three convolution blocks (64, 128 and 256 filters), each with batch normalisation and max pooling, dropout, then global pooling and dense layers.</li>
          <li><strong>Augmentation:</strong> rotation up to 15°, width and height shifts of 10%, horizontal flips.</li>
          <li><strong>Training:</strong> Adam at a 1e-4 learning rate for 50 epochs, halving the rate when validation loss stalls.</li>
          <li><strong>Result:</strong> about 79% test accuracy, with training accuracy around 95%.</li>
        </ul>
        <figure><img src="src/cifar/model_architecture.png" alt="CNN architecture diagram"></figure>`
    },
    {
      heading: "Webots obstacle-avoiding robot",
      content: `
        <p>A controller class for an e-puck in Webots reads its 8 infrared distance sensors, converted to distance with a calibrated lookup table, and its camera, and drives the two wheel motors.</p>
        <ul>
          <li><strong>Braitenberg steering:</strong> each sensor reading is weighted into the left and right wheel speeds, so the robot curves away from nearby walls.</li>
          <li><strong>Obstacle escape:</strong> when something is directly ahead, it reverses and turns left before carrying on.</li>
        </ul>`
    },
    { heading: "GitHub", content: `<p><a href="https://github.com/KyawLinnKhant/KyawLinnKhant_ARAP" target="_blank" rel="noopener">github.com/KyawLinnKhant/KyawLinnKhant_ARAP</a></p>` }
  ]
};
