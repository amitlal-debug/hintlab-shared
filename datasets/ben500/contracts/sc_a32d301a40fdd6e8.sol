contract ERC20 {
  function balanceOf(address account) public returns (uint256);
}

contract TokenLocker {

    ERC20 public lockedToken = ERC20(0x611171923b84185e9328827CFAaE6630481eCc7a);
    uint256 public fundReleaseTimestamp = 1537833600;
    uint public reservedFundAmount = 18600000 ether;

    function unlockFund() public returns (bool) {
         
        require(fundReleaseTimestamp <= block.timestamp);

         
        require(reservedFundAmount > 0);

         
        uint tokenBalance = lockedToken.balanceOf(address(this));
        require(tokenBalance >= reservedFundAmount);

        return false;
    }
}