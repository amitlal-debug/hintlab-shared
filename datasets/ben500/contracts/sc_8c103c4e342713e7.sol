library SafeMath {

    function subtract(uint256 minuend, uint256 subtrahend) internal pure returns (uint256) {
        require(subtrahend <= minuend, "Subtraction underflow");
        return minuend - subtrahend;
    }
}

contract IncreasingTokenPriceCrowdsale {
  using SafeMath for uint256;

   
  uint256 public saleStartTime = 10;

   
  function getCurrentRate() public view returns (uint256) {
    uint256 timeElapsed = block.timestamp.subtract(saleStartTime);
    return timeElapsed;
  }
}