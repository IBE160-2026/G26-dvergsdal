/*
 * The paper sheets' torn edge, drawn once (spec-hastighet-runde-3.md, AD-22).
 *
 * The edge is the SVG filter #edge-b3 on `.paper-sheet::before`
 * (wedding/components/paper-filters.html). Safari, and every browser on an
 * iPhone, runs that filter again for each new piece of the page it shows, so
 * a long page came in blank while the guest scrolled and then jumped into
 * place (Rikke, 2026-12-12). So in those browsers, once the page has loaded,
 * each sheet is drawn with the same filter, at its own size, into a plain
 * picture, and the sheet shows that picture instead (`is-baked`, site.css).
 * When a sheet changes size, it shows the live filter again until its new
 * picture is ready. If anything fails, the live filter simply stays, and the
 * page looks the same. Other browsers keep the live filter.
 *
 * envelope.js uses `paperSheet.bake` for the card that rises out of the
 * envelope, and `paperSheet.holdFor` so nothing is drawn while the flap opens.
 */
(function () {
  "use strict";
  var root = document.documentElement;
  var filter = document.getElementById("edge-b3");
  if (
    !filter ||
    !window.ResizeObserver ||
    !window.Promise ||
    !window.URL ||
    !URL.createObjectURL ||
    window.matchMedia("(forced-colors: active)").matches
  ) {
    return; // the live filter stays (forced colours drop the edge anyway)
  }

  // A tall sheet is drawn in bands of about this many screen pixels, one at a
  // time, so the page never stops answering for long (a 3,100px sheet is 15
  // million pixels at 3x).
  var BAND_PIXELS = 500000;
  // How far the filter reaches from a pixel (wave 4, blurs and shadow about
  // 21): each band is drawn with this much paper around it, so the bands meet
  // with no seam, and the picture reaches this far out from the sheet.
  var REACH = 32;
  var RESIZE_WAIT_MS = 300; // a sheet that is still changing size waits

  function cssUrl(name) {
    var value = getComputedStyle(root).getPropertyValue(name).trim();
    var match = /^url\(["']?data:image\/svg\+xml,(.*?)["']?\)$/.exec(value);
    return match
      ? "data:image/svg+xml," + encodeURIComponent(match[1].replace(/%23/g, "#"))
      : "";
  }

  // One drawing at a time, so the page never stalls for long, and none starts
  // while drawing is held (the envelope's flap).
  var queue = Promise.resolve();
  var heldUntil = 0;

  function whenFree(step) {
    queue = queue.then(function () {
      return new Promise(function (resolve) {
        function start() {
          var wait = heldUntil - Date.now();
          if (wait > 0) {
            window.setTimeout(start, wait);
          } else {
            step(resolve);
          }
        }
        window.setTimeout(start, 0);
      });
    });
  }

  // Draws a picture (here always an SVG) into a canvas of the given size and
  // hands the canvas on.
  function paint(source, pixelWidth, pixelHeight, then, fail) {
    whenFree(function (next) {
      var picture = new Image();
      picture.onload = function () {
        var canvas = null;
        try {
          canvas = document.createElement("canvas");
          canvas.width = pixelWidth;
          canvas.height = pixelHeight;
          canvas.getContext("2d").drawImage(picture, 0, 0, pixelWidth, pixelHeight);
        } catch (error) {
          canvas = null; // a browser that will not draw it keeps the live filter
        }
        next();
        if (canvas) {
          then(canvas);
        } else if (fail) {
          fail();
        }
      };
      picture.onerror = function () {
        next();
        if (fail) {
          fail();
        }
      };
      picture.src = source;
    });
  }

  function svgSource(markup) {
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(markup);
  }

  // The two paper textures are small tiles of SVG noise. Each is drawn once,
  // at the screen's pixels: drawn inside a bigger SVG instead, Safari made
  // the noise again for every tile, 15 s for each band of a sheet.
  var textures = {};

  function texture(name, side, ratio, then) {
    var key = name + "@" + ratio;
    var entry = textures[key];
    if (!entry) {
      var source = cssUrl(name);
      entry = textures[key] = { tile: null, waiting: [] };
      var failed = function () {
        delete textures[key]; // tried again next time
        entry.waiting.splice(0).forEach(function (waiter) {
          waiter(null);
        });
      };
      if (!source) {
        window.setTimeout(failed, 0);
      } else {
        var pixels = Math.round(side * ratio);
        paint(source, pixels, pixels, function (drawn) {
          // Copied out as plain pixels: Safari otherwise keeps the drawing
          // and makes the noise again each time the tile is used.
          var tile = document.createElement("canvas");
          tile.width = tile.height = pixels;
          tile.getContext("2d").putImageData(
            drawn.getContext("2d").getImageData(0, 0, pixels, pixels),
            0,
            0
          );
          entry.tile = tile;
          entry.waiting.splice(0).forEach(function (waiter) {
            waiter(tile);
          });
        }, failed);
      }
    }
    if (entry.tile) {
      then(entry.tile);
    } else {
      entry.waiting.push(then);
    }
  }

  // The paper itself, as `.paper-sheet::before` paints it: cream, then the
  // fibre and the grain on top, each blended with `overlay`. `from` is the
  // first row, so the tiles line up with the rest of the sheet.
  function paperBand(cream, fibre, grain, width, from, height) {
    var canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    var context = canvas.getContext("2d");
    context.fillStyle = cream;
    context.fillRect(0, 0, width, height);
    context.globalCompositeOperation = "overlay";
    [fibre, grain].forEach(function (tile) {
      context.save();
      context.translate(0, -from);
      context.fillStyle = context.createPattern(tile, "repeat");
      context.fillRect(0, from, width, height);
      context.restore();
    });
    return canvas;
  }

  // The paper is drawn on a canvas, and the filter gives only the torn
  // outline and the shadow; the two are laid together on the canvas. The
  // textures never go through the filter: there Safari blends them wrongly
  // and the sheet turns yellow (Rikke, 2026-12-11).
  //
  // The picture covers the filter's own region (10 % out to each side and
  // above, 15 % below, at most REACH) and is drawn one canvas pixel per
  // screen pixel, every edge on a whole pixel: scaled even by a fraction of a
  // pixel, the fine grain would be smoothed away by half. Sizes below are in
  // screen pixels, with the sheet's top left corner at 0, as in the filter's
  // own space.
  function draw(width, height, screen, job) {
    var cream = getComputedStyle(root).getPropertyValue("--color-panel-cream").trim();
    if (!cream || !width || !height) {
      job.giveUp();
      return;
    }
    var ratio = Math.min(screen, 3);
    texture("--fibre-sheet", 360, ratio, function (fibre) {
      texture("--grain-sheet", 240, ratio, function (grain) {
        if (!fibre || !grain) {
          job.giveUp();
          return;
        }
        drawSheet(width, height, ratio, screen, function (width, from, height) {
          return paperBand(cream, fibre, grain, width, from, height);
        }, job);
      });
    });
  }

  // `job.wanted()` says whether anyone still needs the picture: a band that is
  // no longer wanted is not drawn. `job.done(picture)` or `job.giveUp()` is
  // called once.
  function drawSheet(width, height, ratio, screen, paper, job) {
    var pixels = function (length) {
      return Math.ceil(length * ratio - 0.001); // up to a whole pixel
    };
    var units = function (count) {
      return count / ratio; // back to the page's own units
    };
    var reach = pixels(REACH);
    var paperWidth = pixels(width);
    var paperHeight = pixels(height);
    // The filter's region, but no further out than the edge and shadow
    // reach: a box that stood out further would make a long page longer.
    var side = Math.min(pixels(0.1 * width), reach);
    var top = Math.min(pixels(0.1 * height), reach);
    var left = side;
    var boxWidth = side + paperWidth + side;
    var boxHeight = top + paperHeight + Math.min(pixels(0.15 * height), reach);
    var rows = Math.max(64, Math.floor(BAND_PIXELS / boxWidth));
    if (ratio === Math.round(ratio)) {
      // Each band starts on a whole page pixel, so the browser places the
      // layers with no gap or overlap between them.
      rows = Math.max(ratio, rows - (rows % ratio));
    }

    var layers = [];
    var waiting = 0;
    var failed = false;

    function stop() {
      if (!failed) {
        failed = true;
        layers.forEach(function (layer) {
          if (layer.url) {
            URL.revokeObjectURL(layer.url);
          }
        });
        job.giveUp();
      }
    }

    function finished() {
      if (failed || waiting > 0) {
        return;
      }
      var list = function (part) {
        return layers.map(part).join(", ");
      };
      job.done({
        url: list(function (layer) {
          return 'url("' + layer.url + '")';
        }),
        position: list(function (layer) {
          return "0 " + units(layer.top) + "px";
        }),
        size: list(function (layer) {
          return "100% " + units(layer.height) + "px";
        }),
        urls: layers.map(function (layer) {
          return layer.url;
        }),
        left: units(left),
        top: units(top),
        width: units(boxWidth),
        height: units(boxHeight),
        // Only a screen finer than 3x gets fewer pixels, scaled up smoothly.
        rendering: ratio < screen ? "auto" : "pixelated"
      });
    }

    // One band: the box's rows `from` to `to`, counted from the box's top.
    function band(from, to) {
      var sheetFrom = from - top;
      var sheetTo = to - top;
      var paperFrom = Math.max(0, sheetFrom - reach);
      var paperTo = Math.min(paperHeight, sheetTo + reach);
      if (paperTo <= paperFrom) {
        return; // only empty space under the sheet's shadow
      }
      var layer = { top: from, height: to - from, url: "" };
      layers.push(layer);
      waiting += 1;
      whenFree(function (next) {
        if (failed || !job.wanted()) {
          stop();
          next();
          return;
        }
        next();
        // The filter on a plain white sheet of this band and its reach gives
        // the torn outline and the shadow: they come from the sheet's shape
        // only, not from its paper, so no picture of the paper has to go into
        // the SVG (that cost a PNG and its decoding, about 1 s per band on a
        // slow phone).
        var region = filter.cloneNode(true);
        var regionFrom = Math.max(-top, sheetFrom - reach);
        var regionTo = Math.min(boxHeight - top, sheetTo + reach);
        region.setAttribute("filterUnits", "userSpaceOnUse");
        region.setAttribute("x", units(-left));
        region.setAttribute("y", units(regionFrom));
        region.setAttribute("width", units(boxWidth));
        region.setAttribute("height", units(regionTo - regionFrom));
        var shape = function (part) {
          var only = region.cloneNode(true);
          var merge = only.querySelector("feMerge");
          [].slice.call(merge.children).forEach(function (node) {
            if (node.getAttribute("in") !== part) {
              node.remove();
            }
          });
          return svgSource('<svg xmlns="http://www.w3.org/2000/svg" width="' + boxWidth +
            '" height="' + (to - from) + '" viewBox="' + [units(-left), units(sheetFrom),
            units(boxWidth), units(to - from)].join(" ") + '"><defs>' + only.outerHTML +
            '</defs><rect filter="url(#edge-b3)" y="' + units(paperFrom) + '" width="' +
            units(paperWidth) + '" height="' + units(paperTo - paperFrom) +
            '" fill="#fff"/></svg>');
        };
        paint(shape("shadow"), boxWidth, to - from, function (canvas) {
          paint(shape("sheet"), boxWidth, to - from, function (outline) {
            try {
              // The paper, cut to the torn outline, on top of the shadow, as
              // the filter's own feMerge lays them.
              var sheet = paper(paperWidth, paperFrom, paperTo - paperFrom);
              var cut = sheet.getContext("2d");
              cut.globalCompositeOperation = "destination-in";
              cut.drawImage(outline, -left, sheetFrom - paperFrom);
              canvas.getContext("2d").drawImage(sheet, left, paperFrom - sheetFrom);
            } catch (error) {
              stop(); // the live filter stays
              return;
            }
            keep(canvas, layer);
          }, stop);
        }, stop);
      });
    }

    // The band's picture becomes a blob for the sheet's background.
    function keep(canvas, layer) {
      if (failed) {
        return;
      }
      canvas.toBlob(function (blob) {
        if (blob && !failed) {
          layer.url = URL.createObjectURL(blob);
        } else {
          stop();
        }
        waiting -= 1;
        finished();
      });
    }

    for (var from = 0; from < boxHeight; from += rows) {
      band(from, Math.min(from + rows, boxHeight));
    }
  }

  // Sheets of the same size share one picture. A picture no sheet uses any
  // more is freed; the envelope's card keeps its own (`kept`).
  var pictures = {};
  var observed = [];
  var sizes = new WeakMap();

  function keyFor(width, height) {
    return width + "x" + height + "@" + (window.devicePixelRatio || 1);
  }

  function inUse(key) {
    return observed.some(function (sheet) {
      return sizes.get(sheet) === key;
    });
  }

  function free(key) {
    var entry = pictures[key];
    if (entry && !entry.kept && !inUse(key)) {
      delete pictures[key];
      if (entry.picture) {
        entry.picture.urls.forEach(function (url) {
          URL.revokeObjectURL(url);
        });
      }
    }
  }

  // `forSheet` is false for the envelope's card, which is always wanted.
  function bake(width, height, then, forSheet) {
    var key = keyFor(width, height);
    var entry = pictures[key];
    if (!entry) {
      entry = pictures[key] = { picture: null, waiting: [], kept: false };
      draw(width, height, window.devicePixelRatio || 1, {
        wanted: function () {
          return entry.kept || inUse(key);
        },
        done: function (picture) {
          entry.picture = picture;
          entry.waiting.splice(0).forEach(function (waiter) {
            waiter(picture);
          });
        },
        giveUp: function () {
          if (pictures[key] === entry) {
            delete pictures[key]; // the live filter stays; tried again on a new size
          }
        }
      });
    }
    entry.kept = entry.kept || !forSheet;
    if (entry.picture) {
      then(entry.picture);
    } else {
      entry.waiting.push(then);
    }
    return key;
  }

  var PROPERTIES = {
    url: "--sheet-baked",
    position: "--sheet-baked-position",
    size: "--sheet-baked-size",
    left: "--sheet-baked-left",
    top: "--sheet-baked-top",
    width: "--sheet-baked-width",
    height: "--sheet-baked-height",
    rendering: "--sheet-baked-rendering"
  };

  // The sheet shows the picture instead of the live filter (site.css).
  function show(element, picture) {
    Object.keys(PROPERTIES).forEach(function (name) {
      var value = picture[name];
      element.style.setProperty(PROPERTIES[name], typeof value === "number" ? value + "px" : value);
    });
    element.classList.add("is-baked");
  }

  function hide(element) {
    element.classList.remove("is-baked");
    Object.keys(PROPERTIES).forEach(function (name) {
      element.style.removeProperty(PROPERTIES[name]);
    });
  }

  window.paperSheet = {
    bake: bake,
    show: show,
    holdFor: function (ms) {
      heldUntil = Math.max(heldUntil, Date.now() + ms);
    }
  };

  // Each sheet on the page, except the envelope's own copies (envelope.js
  // handles those).
  var timers = new WeakMap();

  function measured(entries) {
    entries.forEach(function (entry) {
      var box = entry.borderBoxSize && entry.borderBoxSize[0];
      if (!box) {
        return;
      }
      var sheet = entry.target;
      if (!box.inlineSize || !box.blockSize) {
        return; // not shown (a closed dialog): measured again when it opens
      }
      var key = keyFor(box.inlineSize, box.blockSize);
      var before = sizes.get(sheet);
      if (before === key) {
        return;
      }
      if (before) {
        hide(sheet); // never a stretched picture
      }
      sizes.set(sheet, key);
      if (before) {
        free(before); // and an unfinished drawing for it stops
      }
      window.clearTimeout(timers.get(sheet));
      timers.set(sheet, window.setTimeout(function () {
        bake(box.inlineSize, box.blockSize, function (picture) {
          if (sizes.get(sheet) === key) {
            show(sheet, picture);
          }
        }, true);
      }, RESIZE_WAIT_MS));
    });
  }

  // Only Safari's engine (WebKit, which every iPhone browser uses) runs the
  // filter again while the guest scrolls. Chrome, Edge and Firefox draw the
  // live filter smoothly, and drawing every sheet would only cost them time:
  // with a phone's speed in Edge, a long page took 30–50 s of one-second
  // stalls (measured 2026-12-13). The engine cannot be detected by a feature,
  // so this asks who made it.
  var webkit = /Apple/.test(navigator.vendor || "");

  function start() {
    if (!webkit) {
      return;
    }
    var observer = new ResizeObserver(measured);
    document.querySelectorAll(".paper-sheet").forEach(function (sheet) {
      if (!sheet.closest("[data-envelope], .envelope-flying")) {
        observed.push(sheet);
        observer.observe(sheet);
      }
    });
    // Forced colours switched on later drop the edge: back to the plain sheet.
    var forced = window.matchMedia("(forced-colors: active)");
    if (forced.addEventListener) {
      forced.addEventListener("change", function () {
        if (forced.matches) {
          observer.disconnect();
          observed.splice(0).forEach(function (sheet) {
            window.clearTimeout(timers.get(sheet));
            sizes.delete(sheet);
            hide(sheet);
          });
        }
      });
    }
  }

  if (document.readyState === "complete") {
    start();
  } else {
    window.addEventListener("load", start);
  }
})();
