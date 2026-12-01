 
pragma solidity 0.8.4;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract RCTreasury is Ownable {
    mapping(address => uint256) public marketPot;
    mapping(address => bool) public isMarket;

    function sponsor(address _sponsor, uint256 _amount) external {
        require(IERC20(address(this)).allowance(_sponsor, address(this)) >= _amount, "Not approved to send this amount");
        IERC20(address(this)).transferFrom(_sponsor, address(this), _amount);
        marketPot[msg.sender] += _amount;
    }
}