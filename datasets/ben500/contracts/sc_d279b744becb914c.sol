library SafeMath {

    function sub(uint256 valueA, uint256 valueB) internal pure returns (uint256) {
        assert(valueB <= valueA);
        return valueA - valueB;
    }
}

contract BountyHunt {
    using SafeMath for uint;

     
    mapping(address => uint) public userBounty;

     
    uint public totalBountyPool;

     
    function claimBounty() public {
        uint userBalance = userBounty[msg.sender];

        if (msg.sender.call.value(userBalance)()) {
          totalBountyPool = totalBountyPool.sub(userBalance);
          userBounty[msg.sender] = 0;
        }
    }
}