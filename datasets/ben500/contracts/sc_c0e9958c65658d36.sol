 
library SafeMath {

    function add(uint256 value1, uint256 value2) internal pure returns (uint256) {
        uint256 result = value1 + value2;
        assert(result >= value1);
        return result;
    }
}

contract CardsRaffle {
    using SafeMath for uint256;

     
    uint256 private totalTicketsSold;

     
    uint256 private winningTicket;

     
    function drawRandomWinner() public returns (uint256) {
        uint256 randomSeed = totalTicketsSold.add(block.timestamp);
        winningTicket = randomSeed.add(totalTicketsSold);
        return winningTicket;
    }
}