;;; ====================================================================
;;;  The Last Loop -- adversary domain (STRIPS, typed, positive
;;;  preconditions only, so that it can be solved by Pyperplan without
;;;  any ADL extension).
;;;
;;;  Two kinds of vehicles share the loop:
;;;    av - autonomous adversary cars (the Warden and the Scavenger)
;;;    mv - the manual vehicle driven by the player
;;; ====================================================================
(define (domain lastloop)
  (:requirements :strips :typing)

  (:types
     station vehicle - object
     av mv - vehicle
     warden scavenger - av)

  (:predicates
     ;; --- static / derived map knowledge -----------------------------
     (link ?a - station ?b - station)      ; a one-way track a -> b
     (clear ?a - station ?b - station)     ; the track is open for traffic
     (sealed ?a - station ?b - station)    ; the Warden has cut this track
     (exit ?s - station)                   ; the only way off the loop
     ;; --- dynamic vehicle knowledge ----------------------------------
     (at ?v - vehicle ?s - station)        ; vehicle v is at station s
     (fuse-at ?s - station)                ; the fuse lies on the platform
     (has-fuse ?v - vehicle)               ; vehicle v carries the fuse
     (caught ?v - vehicle)                 ; v has been seized by the Warden
     (escaped ?v - vehicle)                ; v has left the loop with the loot
     )

  ;; ------------------------------------------------------------------
  ;; 1. cruise : drive one track segment (used by both adversaries)
  ;; ------------------------------------------------------------------
  (:action cruise
     :parameters (?v - av ?from - station ?to - station)
     :precondition (and (at ?v ?from)
                        (link ?from ?to)
                        (clear ?from ?to))
     :effect (and (not (at ?v ?from))
                  (at ?v ?to)))

  ;; ------------------------------------------------------------------
  ;; 2. seize : the Warden captures the player's car on the platform
  ;; ------------------------------------------------------------------
  (:action seize
     :parameters (?w - warden ?p - mv ?s - station)
     :precondition (and (at ?w ?s)
                        (at ?p ?s))
     :effect (caught ?p))

  ;; ------------------------------------------------------------------
  ;; 3. cut-off : the Warden welds a track shut (temporary in the game,
  ;;              permanent inside a single planning episode)
  ;; ------------------------------------------------------------------
  (:action cut-off
     :parameters (?w - warden ?a - station ?b - station)
     :precondition (and (at ?w ?a)
                        (link ?a ?b)
                        (clear ?a ?b))
     :effect (and (not (clear ?a ?b))
                  (sealed ?a ?b)))

  ;; ------------------------------------------------------------------
  ;; 4. pounce : the Scavenger rips the (live) fuse out of the player's
  ;;             car; it can only do this when both share a platform
  ;; ------------------------------------------------------------------
  (:action pounce
     :parameters (?s - scavenger ?p - mv ?x - station)
     :precondition (and (at ?s ?x)
                        (at ?p ?x)
                        (has-fuse ?p))
     :effect (and (not (has-fuse ?p))
                  (has-fuse ?s)))

  ;; ------------------------------------------------------------------
  ;; 5. extract : the Scavenger leaves the loop with the fuse
  ;; ------------------------------------------------------------------
  (:action extract
     :parameters (?s - scavenger ?x - station)
     :precondition (and (at ?s ?x)
                        (exit ?x)
                        (has-fuse ?s))
     :effect (and (not (at ?s ?x))
                  (not (has-fuse ?s))
                  (escaped ?s)))
)
