library SafeMath {

    function sub(uint256 minuend, uint256 subtrahend) internal pure returns (uint256) {
        assert(subtrahend <= minuend);
        return minuend - subtrahend;
    }
}

contract Zmbc {
    using SafeMath for uint256;

     
    uint256 public constant PRICE_CHANGE_DEADLINE = 1533364469;

    





    function setPrices(uint256 updatedSellPrice, uint256 updatedBuyPrice) public returns (uint256) {
        require(block.timestamp <= PRICE_CHANGE_DEADLINE, "Price change deadline has passed");
        return updatedBuyPrice.sub(updatedSellPrice);
    }
}