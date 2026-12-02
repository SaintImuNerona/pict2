use std::io;

struct Point { x: i64, y: i64 }

impl Point {
    fn new(x: i64, y: i64) -> Self {
        Self { x, y }
    }
    
    fn dist(&self, pt: &Point) -> f64 {
        let a = self.x - pt.x;
        let b = self.y - pt.y;
        
        ( (a * a) as f64 + (b * b) as f64).sqrt()
    }
    
    fn slope(&self, pt: &Point) -> f64 {
        let a = self.x - pt.x;
        let b = self.y - pt.y;
        
        b as f64 / a as f64
    }
    
    fn tetha(&self, pt: &Point) -> f64 {
        let a = self.x - pt.x;
        let b = self.y - pt.y;
        
        (b as f64).atan2(a as f64).to_degrees()
    }
}

fn main() {
    let origin = Point::new(0,0);
    let pt = Point::new(3,4);
    
    let dist = pt.dist(&origin);
    
    let slo = pt.slope(&origin);
    
    let te = pt.tetha(&origin);
    
    println!("{}", dist);
    println!("{}", slo);
    println!("{}", te);
    println!("{}", slo.atan().to_degrees());
    println!();
}

fn input() -> i32 {
    let mut input = String::new();
    io::stdin()
        .read_line(&mut input)
        .expect("Failed to read line");
    
    let input: i32 = input.trim().parse().unwrap();
    input
}